#!/usr/bin/env python3
"""Run a command with a deadline that also reaps detached descendants on Linux.

GitHub's step timeout and the GNU timeout command both signal the direct shell,
but Rubrova's native preview launches PostgreSQL, lsFusion and Tomcat in separate
sessions. This wrapper snapshots the full /proc parent tree and terminates every
descendant if the command exceeds its deadline, so detached JVMs cannot keep the
Actions step alive.
"""
from __future__ import annotations

import argparse
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Iterable


def process_parent_map() -> dict[int, int]:
    """Return PID -> PPID for readable Linux processes, ignoring races."""
    parents: dict[int, int] = {}
    proc_root = Path("/proc")
    if not proc_root.is_dir():
        return parents
    for entry in proc_root.iterdir():
        if not entry.name.isdigit():
            continue
        try:
            stat = (entry / "stat").read_text(encoding="utf-8")
            # comm is parenthesized and may itself contain spaces or ')'.
            closing = stat.rfind(")")
            fields = stat[closing + 2 :].split()
            if len(fields) >= 2:
                parents[int(entry.name)] = int(fields[1])
        except (OSError, ValueError, IndexError):
            continue
    return parents


def descendant_pids(root_pid: int, parents: dict[int, int] | None = None) -> list[int]:
    """Return descendants deepest-first; detached sessions remain discoverable."""
    parents = parents if parents is not None else process_parent_map()
    children: dict[int, list[int]] = {}
    for pid, parent in parents.items():
        children.setdefault(parent, []).append(pid)

    ordered: list[int] = []
    seen = {root_pid}

    def visit(parent: int) -> None:
        for child in children.get(parent, []):
            if child in seen:
                continue
            seen.add(child)
            visit(child)
            ordered.append(child)

    visit(root_pid)
    return ordered


def process_state(pid: int) -> str | None:
    try:
        stat = Path("/proc", str(pid), "stat").read_text(encoding="utf-8")
        fields = stat[stat.rfind(")") + 2 :].split()
        return fields[0] if fields else None
    except (OSError, ValueError, IndexError):
        return None


def signal_pids(pids: Iterable[int], sig: int) -> None:
    for pid in pids:
        try:
            os.kill(pid, sig)
        except ProcessLookupError:
            pass
        except PermissionError:
            print(f"RUBROVA_PROCESS_TREE_SIGNAL_DENIED=pid:{pid}", flush=True)


def terminate_process_tree(root_pid: int, grace_seconds: float) -> None:
    # Snapshot descendants before signalling the supervisor; some may become
    # reparented to PID 1 as soon as their parent exits.
    descendants = descendant_pids(root_pid)
    initial_tree = descendants + [root_pid]
    print(
        "RUBROVA_PROCESS_TREE_TERMINATE="
        f"root:{root_pid} descendants:{len(descendants)} signal:TERM",
        flush=True,
    )
    signal_pids(initial_tree, signal.SIGTERM)

    deadline = time.monotonic() + grace_seconds
    while time.monotonic() < deadline:
        alive = [pid for pid in initial_tree if process_state(pid) not in (None, "Z", "X")]
        if not alive:
            return
        time.sleep(min(0.2, max(0.01, deadline - time.monotonic())))

    # Re-scan for processes spawned during cleanup, including new session groups.
    current = descendant_pids(root_pid)
    kill_list = list(dict.fromkeys(current + descendants + [root_pid]))
    alive = [pid for pid in kill_list if process_state(pid) not in (None, "Z", "X")]
    if alive:
        print(
            "RUBROVA_PROCESS_TREE_FORCE_KILL="
            f"count:{len(alive)} signal:KILL",
            flush=True,
        )
        signal_pids(alive, signal.SIGKILL)


def run(command: list[str], timeout_seconds: float, grace_seconds: float, heartbeat_seconds: float) -> int:
    process = subprocess.Popen(command, start_new_session=(os.name == "posix"))
    started = time.monotonic()
    deadline = started + timeout_seconds
    last_heartbeat = started

    def forward_signal(signum: int, _frame: object) -> None:
        print(f"RUBROVA_PROCESS_TREE_EXTERNAL_SIGNAL={signum}", flush=True)
        terminate_process_tree(process.pid, grace_seconds)
        raise SystemExit(128 + signum)

    if os.name == "posix":
        signal.signal(signal.SIGTERM, forward_signal)
        signal.signal(signal.SIGINT, forward_signal)

    print(
        "RUBROVA_PROCESS_TREE_WATCHDOG=started "
        f"pid:{process.pid} limit_seconds:{timeout_seconds:g} "
        f"grace_seconds:{grace_seconds:g}",
        flush=True,
    )

    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            elapsed = int(time.monotonic() - started)
            print(
                "RUBROVA_PROCESS_TREE_TIMEOUT=true "
                f"elapsed_seconds:{elapsed} limit_seconds:{timeout_seconds:g}",
                flush=True,
            )
            terminate_process_tree(process.pid, grace_seconds)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                terminate_process_tree(process.pid, 1)
                process.wait(timeout=5)
            return 124

        try:
            result = process.wait(timeout=min(heartbeat_seconds, remaining))
            elapsed = int(time.monotonic() - started)
            print(
                "RUBROVA_PROCESS_TREE_WATCHDOG=finished "
                f"elapsed_seconds:{elapsed} exit_code:{result}",
                flush=True,
            )
            return result
        except subprocess.TimeoutExpired:
            now = time.monotonic()
            if now - last_heartbeat >= heartbeat_seconds:
                elapsed = int(now - started)
                print(
                    "RUBROVA_PROCESS_TREE_WATCHDOG_RUNNING="
                    f"elapsed_seconds:{elapsed} limit_seconds:{timeout_seconds:g}",
                    flush=True,
                )
                last_heartbeat = now


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout-seconds", type=float, required=True)
    parser.add_argument("--grace-seconds", type=float, default=20)
    parser.add_argument("--heartbeat-seconds", type=float, default=30)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)

    command = args.command
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        parser.error("debe indicarse el comando después de --")
    if args.timeout_seconds <= 0 or args.grace_seconds < 0 or args.heartbeat_seconds <= 0:
        parser.error("los tiempos deben ser positivos (grace-seconds puede ser cero)")
    if not Path("/proc").is_dir():
        parser.error("el watchdog de árbol de procesos requiere Linux con /proc")

    return run(command, args.timeout_seconds, args.grace_seconds, args.heartbeat_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
