#!/usr/bin/env python3
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from run_with_process_tree_timeout import descendant_pids, process_state


SCRIPT = Path(__file__).with_name("run_with_process_tree_timeout.py")


class ProcessTreeTimeoutTests(unittest.TestCase):
    def test_descendants_include_processes_in_detached_sessions(self) -> None:
        child_code = "import time; time.sleep(30)"
        parent_code = (
            "import subprocess,sys,time; "
            "child=subprocess.Popen([sys.executable,'-c',sys.argv[1]],start_new_session=True); "
            "open(sys.argv[2],'w').write(str(child.pid)); "
            "time.sleep(30)"
        )
        with tempfile.TemporaryDirectory() as directory:
            pid_file = Path(directory) / "child.pid"
            parent = subprocess.Popen(
                [sys.executable, "-c", parent_code, child_code, str(pid_file)],
                start_new_session=True,
            )
            try:
                deadline = time.monotonic() + 3
                while time.monotonic() < deadline and not pid_file.exists():
                    time.sleep(0.05)
                self.assertTrue(pid_file.exists())
                child_pid = int(pid_file.read_text())
                self.assertIn(child_pid, descendant_pids(parent.pid))
                self.assertEqual(process_state(child_pid), "S")
            finally:
                for pid in descendant_pids(parent.pid) + [parent.pid]:
                    try:
                        os.kill(pid, 9)
                    except ProcessLookupError:
                        pass
                parent.wait(timeout=3)

    def test_timeout_kills_root_and_detached_descendant(self) -> None:
        child_code = "import time; time.sleep(30)"
        parent_code = (
            "import subprocess,sys,time; "
            "child=subprocess.Popen([sys.executable,'-c',sys.argv[1]],start_new_session=True); "
            "open(sys.argv[2],'w').write(str(child.pid)); "
            "time.sleep(30)"
        )
        with tempfile.TemporaryDirectory() as directory:
            pid_file = Path(directory) / "child.pid"
            result = subprocess.run(
                [
                    sys.executable, str(SCRIPT),
                    "--timeout-seconds", "0.7",
                    "--grace-seconds", "0.7",
                    "--heartbeat-seconds", "0.2",
                    "--", sys.executable, "-c", parent_code, child_code, str(pid_file),
                ],
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                timeout=8,
                check=False,
            )
            self.assertEqual(result.returncode, 124, result.stdout)
            self.assertIn("RUBROVA_PROCESS_TREE_TIMEOUT=true", result.stdout)
            self.assertIn("RUBROVA_PROCESS_TREE_TERMINATE=", result.stdout)
            self.assertTrue(pid_file.exists(), result.stdout)
            child_pid = int(pid_file.read_text())
            # A killed process can remain briefly as a zombie until init reaps it.
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline and process_state(child_pid) not in (None, "Z", "X"):
                time.sleep(0.05)
            self.assertIn(process_state(child_pid), (None, "Z", "X"))


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ProcessTreeTimeoutTests)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(suite)
    print("PROCESS_TREE_TIMEOUT_TESTS=" + ("passed" if result.wasSuccessful() else "failed"))
    raise SystemExit(0 if result.wasSuccessful() else 1)
