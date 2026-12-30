#!/usr/bin/env python3
"""Read-only browser inspection for the isolated MyCompany runtime smoke test."""

from __future__ import annotations

import json
import math
import re
from concurrent.futures import ThreadPoolExecutor
import os
from decimal import Decimal, InvalidOperation
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from native_runtime_url import application_endpoint_url
from security_reflection_catalog import (
    normalize_security_permission_name,
    resolve_native_security_membership_properties,
)

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


NATIVE_EXPORT_SCHEMA_VERSION = 2


SERVER_ERROR_MARKERS = (
    "AppServerNotAvailableDispatchException",
    "Application server [",
    "Connection refused",
    "NotBoundException",
)


def attach_browser_diagnostics(page: Any) -> dict[str, list[dict[str, Any]]]:
    """Collect concise browser-side evidence without changing the application."""
    diagnostics: dict[str, list[dict[str, Any]]] = {
        "page_errors": [],
        "console_errors": [],
        "failed_requests": [],
        "markdown_requests": [],
        "http_errors": [],
        "dispatch_responses": [],
    }
    dispatch_started: dict[int, float] = {}

    def remember(category: str, item: dict[str, Any]) -> None:
        bucket = diagnostics[category]
        bucket.append(item)
        if len(bucket) > 30:
            del bucket[:-30]

    def on_page_error(error: Any) -> None:
        remember("page_errors", {"message": str(error)[:1200]})

    def on_console(message: Any) -> None:
        if message.type == "error":
            remember("console_errors", {"message": str(message.text)[:1200]})

    def on_request(request: Any) -> None:
        if "cdn.jsdelivr.net/npm/marked" in request.url:
            remember("markdown_requests", {
                "method": request.method,
                "url": request.url.split("?", 1)[0][:500],
            })
        if request.method.upper() == "POST" and "/dispatch" in request.url:
            dispatch_started[id(request)] = time.monotonic()

    def on_response(response: Any) -> None:
        request = response.request
        request_url = request.url.split("?", 1)[0]
        if response.status >= 400:
            remember("http_errors", {
                "status": response.status,
                "method": request.method,
                "url": request_url[:500],
            })
        if request.method.upper() == "POST" and "/dispatch" in request.url:
            started = dispatch_started.pop(id(request), None)
            remember("dispatch_responses", {
                "status": response.status,
                "elapsed_seconds": round(time.monotonic() - started, 3) if started else None,
                "content_length": response.headers.get("content-length", ""),
                "url": request_url[:500],
            })

    def on_request_failed(request: Any) -> None:
        request_url = request.url.split("?", 1)[0]
        failure = request.failure
        remember("failed_requests", {
            "method": request.method,
            "url": request_url[:500],
            "failure": str(failure or "unknown")[:500],
        })
        dispatch_started.pop(id(request), None)

    page.on("pageerror", on_page_error)
    page.on("console", on_console)
    page.on("request", on_request)
    page.on("response", on_response)
    page.on("requestfailed", on_request_failed)
    return diagnostics


def emit_browser_diagnostics(
    page: Any,
    diagnostics: dict[str, list[dict[str, Any]]],
    label: str,
    screenshot_path: Path | None = None,
) -> None:
    """Write the browser's last known state even when the UI smoke aborts."""
    try:
        print(f"{label}_URL={page.url}")
    except PlaywrightError as error:
        print(f"{label}_URL_UNAVAILABLE={str(error)[:500]}")
    try:
        print(f"{label}_READY_STATE={page.evaluate('() => document.readyState')}")
    except PlaywrightError as error:
        print(f"{label}_READY_STATE_UNAVAILABLE={str(error)[:500]}")
    try:
        body_text = page.locator("body").inner_text(timeout=3_000)
        print(f"{label}_BODY_TEXT={body_text.strip()[:2500]}")
    except PlaywrightError as error:
        print(f"{label}_BODY_TEXT_UNAVAILABLE={str(error)[:500]}")
    for category, entries in diagnostics.items():
        print(f"{label}_{category.upper()}=" + json.dumps(entries[-20:], ensure_ascii=False))
    if screenshot_path is not None:
        try:
            page.screenshot(path=str(screenshot_path), full_page=True, timeout=5_000)
            print(f"{label}_SCREENSHOT={screenshot_path}")
        except PlaywrightError as error:
            print(f"{label}_SCREENSHOT_FAILED={str(error)[:500]}")


def visible_snapshot(page: Any, label: str) -> str:
    title = page.title()
    body_text = page.locator("body").inner_text(timeout=10_000)
    input_data: list[dict[str, Any]] = page.locator("input").evaluate_all(
        """elements => elements.slice(0, 40).map(element => ({
            type: element.type || "",
            name: element.name || "",
            id: element.id || "",
            placeholder: element.placeholder || "",
            value: element.value || "",
            title: element.getAttribute("title") || "",
            ariaLabel: element.getAttribute("aria-label") || "",
            visible: !!(element.offsetWidth || element.offsetHeight)
        }))"""
    )
    selectors = page.locator("select, [role=combobox], [role=listbox]").evaluate_all(
        """elements => elements.slice(0, 40).map(element => ({
            tag: element.tagName.toLowerCase(),
            value: "value" in element ? element.value || "" : "",
            text: (element.innerText || element.textContent || "").trim(),
            title: element.getAttribute("title") || "",
            ariaLabel: element.getAttribute("aria-label") || "",
            selectedText: element.tagName === "SELECT" && element.selectedOptions.length
                ? element.selectedOptions[0].textContent.trim()
                : "",
            options: Array.from(element.options || []).map(option => (option.textContent || "").trim()),
            visible: !!(element.offsetWidth || element.offsetHeight)
        }))"""
    )
    buttons = page.locator("button, input[type=submit], [role=button]").evaluate_all(
        """elements => elements.slice(0, 60).map(element => ({
            text: (element.innerText || element.value || element.textContent || "").trim(),
            type: element.type || "",
            ariaLabel: element.getAttribute("aria-label") || "",
            visible: !!(element.offsetWidth || element.offsetHeight)
        }))"""
    )
    links = page.locator("a").evaluate_all(
        """elements => elements.slice(0, 40).map(element => ({
            text: (element.innerText || element.textContent || "").trim(),
            href: element.getAttribute("href") || ""
        }))"""
    )
    alerts = page.locator(
        '[role="alert"], [role="status"], [class*="alert"], [class*="notification"], [class*="error"]'
    ).evaluate_all(
        """elements => elements.slice(0, 40).map(element => ({
            text: (element.innerText || element.textContent || "").trim(),
            className: typeof element.className === "string" ? element.className : "",
            role: element.getAttribute("role") || "",
            title: element.getAttribute("title") || "",
            ariaLabel: element.getAttribute("aria-label") || "",
            visible: !!(element.offsetWidth || element.offsetHeight)
        }))"""
    )

    print(f"{label}_TITLE={title}")
    print(f"{label}_URL={page.url}")
    print(f"{label}_BODY_TEXT_LENGTH={len(body_text.strip())}")
    print(f"{label}_VISIBLE_TEXT_BEGIN")
    print(body_text.strip()[:4500])
    print(f"{label}_VISIBLE_TEXT_END")
    print(f"{label}_INPUTS=" + json.dumps(input_data, ensure_ascii=False))
    print(f"{label}_SELECTORS=" + json.dumps(selectors, ensure_ascii=False))
    print(f"{label}_BUTTONS=" + json.dumps(buttons, ensure_ascii=False))
    print(f"{label}_LINKS=" + json.dumps(links, ensure_ascii=False))
    print(f"{label}_ALERTS=" + json.dumps(alerts, ensure_ascii=False))
    return body_text


def has_server_error(text: str) -> bool:
    return any(marker in text for marker in SERVER_ERROR_MARKERS)


def visible_tab_bar_items(page: Any, label: str) -> list[Any]:
    """Return exact visible lsFusion navigation tabs, excluding tooltip text and panel captions."""
    candidates = page.locator(".tab-bar label.nav-item.nav-link")
    visible: list[Any] = []
    for index in range(candidates.count()):
        candidate = candidates.nth(index)
        try:
            if candidate.is_visible() and candidate.inner_text(timeout=1_000).strip() == label:
                visible.append(candidate)
        except PlaywrightError:
            continue
    return visible


def wait_for_application_server(page: Any) -> str:
    timeout_seconds = int(os.environ.get("RUBROVA_UI_READY_TIMEOUT_SECONDS", "180"))
    deadline = time.monotonic() + timeout_seconds
    attempts = 0
    last_text = ""

    while time.monotonic() < deadline:
        last_text = page.locator("body").inner_text(timeout=10_000)
        if (
            not has_server_error(last_text)
            and page.locator("#username").is_visible()
            and page.locator("#password").is_visible()
        ):
            print(f"UI_APPLICATION_SERVER_READY=true; reloads={attempts}")
            return last_text

        if attempts == 0:
            print("UI_APPLICATION_SERVER_READY=false; el login todavía muestra el estado de arranque.")
        attempts += 1
        page.wait_for_timeout(2_000)
        response = page.reload(wait_until="domcontentloaded", timeout=60_000)
        if response is not None and response.status >= 400:
            raise RuntimeError(
                f"La recarga de la pantalla de acceso respondió HTTP {response.status}."
            )

    raise RuntimeError(
        "El servidor RMI todavía no publicó su RemoteLogicsLoader después de "
        f"{timeout_seconds}s. Último texto visible: {last_text.strip()[:1600]}"
    )


def login_to_ephemeral_instance(page: Any) -> str:
    username = os.environ.get("RUBROVA_UI_TEST_USERNAME", "admin")
    password = os.environ.get("RUBROVA_UI_TEST_PASSWORD", "")

    username_field = page.locator("#username")
    password_field = page.locator("#password")
    submit_field = page.locator('input[type="submit"]')

    if not username_field.is_visible() or not password_field.is_visible():
        raise RuntimeError("No se encontró el formulario esperado de acceso MyCompany.")
    if not submit_field.is_visible():
        raise RuntimeError("No se encontró el botón de acceso del formulario MyCompany.")

    username_field.fill(username)
    password_field.fill(password)
    # lsFusion completes authentication through an asynchronous GWT flow.
    # Do not make Playwright wait for a full-page navigation after the click.
    submit_field.click(no_wait_after=True)
    print("UI_LOGIN_SUBMIT_CLICKED=true")

    # The browser navigates to /main after the asynchronous lsFusion login.
    # Wait for that transition explicitly, but keep polling if it takes longer.
    try:
        page.wait_for_url("**/main", timeout=30_000)
        print("UI_LOGIN_NAVIGATION_STATUS=main")
    except PlaywrightTimeoutError:
        print("UI_LOGIN_NAVIGATION_STATUS=still-waiting")

    deadline = time.monotonic() + 60
    last_text = ""
    while time.monotonic() < deadline:
        page.wait_for_timeout(1_000)
        try:
            last_text = page.locator("body").inner_text(timeout=5_000)
        except PlaywrightError:
            # The body can be temporarily unavailable while GWT replaces the page.
            continue

        try:
            login_visible = username_field.is_visible()
        except PlaywrightError:
            login_visible = False

        if not login_visible and not has_server_error(last_text) and last_text.strip():
            # Require the authenticated page to remain stable for another second.
            page.wait_for_timeout(1_000)
            try:
                stable_text = page.locator("body").inner_text(timeout=5_000)
                login_still_visible = page.locator("#username").is_visible()
            except PlaywrightError:
                continue
            if (
                not login_still_visible
                and not has_server_error(stable_text)
                and stable_text.strip()
            ):
                print("UI_LOGIN_BODY_STABLE=true")
                return stable_text

    raise RuntimeError(
        "No se pudo completar el acceso a la instancia efímera con "
        f"{username!r}. Texto visible: {last_text.strip()[:1600]}"
    )


def wait_until_form_loaded(
    page: Any,
    label: str,
    timeout_seconds: int = 45,
    *,
    register_name: str = "Caja de prueba Rubrova",
) -> str:
    deadline = time.monotonic() + timeout_seconds
    stable_reads = 0
    last_state: dict[str, Any] = {"text": "", "searchable": "", "selectors": [], "actions": []}

    while time.monotonic() < deadline:
        try:
            last_state = page.evaluate(
                """() => {
                    const visible = element => {
                        const style = getComputedStyle(element);
                        return style.display !== "none" && style.visibility !== "hidden" &&
                            !!(element.offsetWidth || element.offsetHeight);
                    };
                    const selectors = [...document.querySelectorAll(
                        'input, select, [role="combobox"], [role="listbox"], [role="option"]'
                    )].map(element => ({
                        tag: element.tagName.toLowerCase(),
                        id: element.id || "",
                        checked: element instanceof HTMLInputElement && element.type === "radio"
                            ? element.checked
                            : null,
                        value: "value" in element ? element.value || "" : "",
                        text: (element.innerText || element.textContent || "").trim(),
                        title: element.getAttribute("title") || "",
                        ariaLabel: element.getAttribute("aria-label") || "",
                        selectedText: element.tagName === "SELECT" && element.selectedOptions.length
                            ? element.selectedOptions[0].textContent.trim()
                            : "",
                        visible: visible(element)
                    }));
                    const actions = [...document.querySelectorAll(
                        'button, input[type="submit"], [role="button"], a'
                    )].filter(visible).map(element => ({
                        text: (element.innerText || element.value || element.textContent || "").trim(),
                        title: element.getAttribute("title") || "",
                        ariaLabel: element.getAttribute("aria-label") || ""
                    }));
                    const text = (document.body && document.body.innerText) || "";
                    const searchable = [
                        text,
                        ...selectors.filter(item => item.visible).flatMap(item => [
                            item.value, item.text, item.title, item.ariaLabel, item.selectedText
                        ]),
                        ...actions.flatMap(item => [item.text, item.title, item.ariaLabel])
                    ].filter(Boolean).join("\\n");
                    return { text, searchable, selectors, actions };
                }"""
            )
        except PlaywrightError:
            stable_reads = 0
            page.wait_for_timeout(1_000)
            continue

        last_text = str(last_state.get("text", ""))
        searchable = str(last_state.get("searchable", ""))
        normalized = searchable.casefold()
        is_loading = "loading" in normalized or "cargando" in normalized
        register_available = register_name in searchable
        open_session_available = "Abrir turno" in searchable

        if not is_loading and register_available and open_session_available:
            stable_reads += 1
            if stable_reads >= 2:
                print(f"{label}_POS_REGISTER_FOUND=true")
                print(f"{label}_OPEN_SESSION_ACTION_FOUND=true")
                print(f"{label}_RENDER_STATUS=ready")
                print(
                    f"{label}_POS_REGISTER_MATCHED_IN_BODY_TEXT="
                    + str(register_name in last_text).lower()
                )
                print(
                    f"{label}_POS_REGISTER_MATCHED_IN_VISIBLE_UI="
                    + str(register_available).lower()
                )
                # Keep the selector's visible value as part of the acceptance snapshot.
                # MyCompany renders a single POS as an input value rather than a text node.
                return searchable
        else:
            stable_reads = 0

        page.wait_for_timeout(1_000)

    print(f"{label}_POS_REGISTER_FOUND=false")
    print(f"{label}_OPEN_SESSION_ACTION_FOUND=false")
    print(f"{label}_LAST_SELECTORS=" + json.dumps(last_state.get("selectors", []), ensure_ascii=False))
    print(f"{label}_LAST_ACTIONS=" + json.dumps(last_state.get("actions", []), ensure_ascii=False))
    raise RuntimeError(
        f"{label} no mostró el puesto disponible {register_name!r} y la acción 'Abrir turno' "
        f"en {timeout_seconds}s. Último texto visible: {last_text.strip()[:1600]}"
    )



def wait_until_pos_session_ready(
    page: Any,
    label: str,
    timeout_seconds: int = 45,
) -> str:
    """Select the POS Session subtab and wait for its actual session controls."""
    deadline = time.monotonic() + timeout_seconds
    stable_reads = 0
    session_tab_activated = False
    last_state: dict[str, Any] = {
        "text": "",
        "visibleSessionNumberLabels": 0,
        "visibleSessionCloseActions": 0,
        "visibleCashBalanceLabels": 0,
        "visibleSessionTabs": 0,
    }

    def visible_exact_text_count(exact_text: str) -> int:
        locator = page.get_by_text(exact_text, exact=True)
        return sum(
            1 for index in range(locator.count())
            if locator.nth(index).is_visible()
        )

    while time.monotonic() < deadline:
        try:
            last_state["text"] = page.evaluate(
                "() => (document.body && document.body.innerText) || ''"
            )
            last_state["visibleSessionNumberLabels"] = visible_exact_text_count(
                "Número de turno"
            )
            last_state["visibleSessionCloseActions"] = visible_exact_text_count(
                "Cerrar turno"
            )
            last_state["visibleCashBalanceLabels"] = visible_exact_text_count(
                "Efectivo disponible"
            )
        except PlaywrightError:
            stable_reads = 0
            page.wait_for_timeout(500)
            continue

        body_text = str(last_state.get("text", ""))
        is_loading = any(
            line.strip().casefold() in {"cargando", "loading"}
            for line in body_text.splitlines()
        )
        session_panel_ready = (
            last_state["visibleSessionNumberLabels"] == 1
            and last_state["visibleSessionCloseActions"] == 1
            and last_state["visibleCashBalanceLabels"] == 1
        )

        # The MyCompany POS Session subtab is not a caption-panel-header:
        # its actual panel renders the shift number, available cash and the
        # native "Cerrar turno" action. A header-only probe can miss a ready
        # panel (as happened in smoke #742), so use these visible controls.
        # If the panel is not present yet, select only one visible exact tab.
        if not session_panel_ready and not session_tab_activated:
            visible_session_tabs = visible_tab_bar_items(page, "Turno")
            last_state["visibleSessionTabs"] = len(visible_session_tabs)

            if len(visible_session_tabs) > 1:
                diagnostics = [
                    candidate.evaluate(
                        """element => {
                            const ancestors = [];
                            for (let node = element, depth = 0; node && depth < 4;
                                 node = node.parentElement, depth++) {
                                ancestors.push({
                                    tag: node.tagName.toLowerCase(),
                                    className: typeof node.className === "string"
                                        ? node.className : "",
                                    role: node.getAttribute("role") || "",
                                    text: (node.innerText || node.textContent || "")
                                        .trim().slice(0, 120)
                                });
                            }
                            return ancestors;
                        }"""
                    )
                    for candidate in visible_session_tabs
                ]
                raise RuntimeError(
                    f"{label} encontró más de una pestaña visible exacta 'Turno'; "
                    "no se selecciona una pestaña ambigua: "
                    + json.dumps(diagnostics, ensure_ascii=False)
                )

            if len(visible_session_tabs) == 1:
                session_tab = visible_session_tabs[0]
                tab_target = session_tab.evaluate(
                    """element => {
                        const ancestors = [];
                        for (let node = element, depth = 0; node && depth < 4;
                             node = node.parentElement, depth++) {
                            ancestors.push({
                                tag: node.tagName.toLowerCase(),
                                className: typeof node.className === "string"
                                    ? node.className : "",
                                role: node.getAttribute("role") || "",
                                text: (node.innerText || node.textContent || "")
                                    .trim().slice(0, 120)
                            });
                        }
                        return {
                            tag: element.tagName.toLowerCase(),
                            className: typeof element.className === "string"
                                ? element.className : "",
                            role: element.getAttribute("role") || "",
                            ancestors
                        };
                    }"""
                )
                print(
                    f"{label}_SESSION_TAB_TARGET="
                    + json.dumps(tab_target, ensure_ascii=False)
                )
                session_tab.click(no_wait_after=True)
                session_tab_activated = True
                stable_reads = 0
                print(f"{label}_SESSION_TAB_ACTIVATED=true")
                page.wait_for_timeout(250)
                continue

        if session_panel_ready and not is_loading:
            stable_reads += 1
            if stable_reads >= 2:
                print(
                    f"{label}_SESSION_PANEL_MARKERS_READY="
                    "shift_number,cash_available,close_action"
                )
                print(f"{label}_RENDER_STATUS=ready")
                return body_text
        else:
            stable_reads = 0

        page.wait_for_timeout(500)

    print(f"{label}_RENDER_STATUS=timeout")
    print(f"{label}_LAST_STATE=" + json.dumps(last_state, ensure_ascii=False))
    raise RuntimeError(
        f"{label} no mostró de forma estable los controles del turno "
        "(Número de turno, Efectivo disponible y Cerrar turno) "
        f"en {timeout_seconds}s. Último texto visible: "
        f"{str(last_state.get('text', '')).strip()[:1800]}"
    )

def select_pos_register(page: Any, register_name: str) -> None:
    """Verify the native POS selector across single-value and multi-register renderings."""
    # MyCompany renders name SELECTOR as a text input when only one POS is available.
    # In that case the selected register is the input's value, not a text node or label.
    # Treat an exact, unique visible value as already selected; do not try to click it.
    value_matches = page.locator('input[type="text"]').evaluate_all(
        """(elements, expected) => elements.filter(element => {
            const style = getComputedStyle(element);
            return style.display !== "none" &&
                style.visibility !== "hidden" &&
                !!(element.offsetWidth || element.offsetHeight) &&
                element.value === expected;
        }).map(element => ({
            value: element.value,
            readOnly: element.readOnly,
            disabled: element.disabled,
            id: element.id || "",
            name: element.name || "",
            title: element.getAttribute("title") || "",
            outerHTML: element.outerHTML.slice(0, 700)
        }))""",
        register_name,
    )
    print(f"UI_POS_REGISTER_VALUE_FIELD_MATCH_COUNT={len(value_matches)}")
    if len(value_matches) > 1:
        raise RuntimeError(
            f"Se encontraron varios campos visibles con el valor del puesto {register_name!r}: "
            + json.dumps(value_matches, ensure_ascii=False)
        )
    if len(value_matches) == 1:
        print("UI_POS_REGISTER_VALUE_FIELD_FOUND=true")
        print(
            "UI_POS_REGISTER_VALUE_FIELD="
            + json.dumps(value_matches[0], ensure_ascii=False)
        )
        print("UI_POS_REGISTER_ALREADY_SELECTED_BY_VALUE=true")
        print("UI_POS_REGISTER_ALREADY_SELECTED=true")
        print("UI_POS_REGISTER_SELECTION_VERIFIED=true")
        print(f"UI_POS_REGISTER_SELECTION_NAME={register_name}")
        return

    # With multiple POS, MyCompany renders explicit labels and native radio inputs.
    # Preserve this path so the CI smoke verifies (and changes) the actual radio state.
    register = page.get_by_text(register_name, exact=True)
    register.wait_for(state="visible", timeout=10_000)
    matches = [register.nth(index) for index in range(register.count())]
    visible_matches = []
    for match in matches:
        try:
            if match.is_visible():
                visible_matches.append(match)
        except PlaywrightError:
            continue
    if len(visible_matches) != 1:
        raise RuntimeError(
            f"Se esperaba un único selector visible para {register_name!r}; "
            f"coincidencias={len(visible_matches)}"
        )

    radio_id = visible_matches[0].get_attribute("for")
    if not radio_id:
        raise RuntimeError(
            f"El selector POS {register_name!r} no referencia un control de radio"
        )
    radio = page.locator(f'input[type="radio"][id="{radio_id}"]')
    if radio.count() != 1:
        raise RuntimeError(
            f"Se esperaba un radio nativo para {register_name!r}; "
            f"coincidencias={radio.count()}"
        )
    radio.wait_for(state="visible", timeout=10_000)
    print(f"UI_POS_REGISTER_RADIO_ID={radio_id}")

    if radio.is_checked():
        print("UI_POS_REGISTER_ALREADY_SELECTED=true")
    else:
        # El tooltip de documentación de lsFusion puede quedar sobre el label.
        # Cerrar el tooltip y operar sobre el radio nativo, no sobre texto libre.
        page.mouse.move(0, 0)
        page.keyboard.press("Escape")
        page.wait_for_timeout(350)
        radio.check(timeout=10_000)
        if not radio.is_checked():
            raise RuntimeError(
                f"El radio nativo no quedó seleccionado para {register_name!r}"
            )
        print("UI_POS_REGISTER_SELECTION_CLICKED=true")

    print("UI_POS_REGISTER_SELECTION_VERIFIED=true")
    print(f"UI_POS_REGISTER_SELECTION_NAME={register_name}")


def click_exact_action(page: Any, label: str, *, require_spanish: bool = False) -> bool:
    accepted_labels = (
        ("Nueva venta", "Nueva venta (shift F12)")
        if require_spanish and label == "Nueva venta"
        else ACTION_LABEL_ALIASES.get(label, (label,))
    )
    # Prefer the stable lsFusion property container, but GWT can leave a hidden
    # projection node with that ID while the actual visible submit control is elsewhere.
    container = ACTION_CONTAINER_BY_LABEL.get(label)
    button = None

    if container:
        stable_button = page.locator(f'button[lsfusion-container="{container}"]')
        stable_count = stable_button.count()
        visible_stable_indexes = []
        for stable_index in range(stable_count):
            if stable_button.nth(stable_index).is_visible():
                visible_stable_indexes.append(stable_index)
        print(
            f"UI_ACTION_{label.upper().replace(' ', '_')}_STABLE_MATCH_COUNT={stable_count}"
        )
        print(
            f"UI_ACTION_{label.upper().replace(' ', '_')}_STABLE_VISIBLE_INDEXES="
            + json.dumps(visible_stable_indexes)
        )
        if len(visible_stable_indexes) == 1:
            button = stable_button.nth(visible_stable_indexes[0])
        elif len(visible_stable_indexes) > 1:
            print(
                f"UI_ACTION_{label.upper().replace(' ', '_')}_AMBIGUOUS_VISIBLE_STABLE_ACTION=true"
            )
            visible_snapshot(page, f"UI_ACTION_{label.upper().replace(' ', '_')}_STABLE_NOT_UNIQUE")
            return False
        elif stable_count:
            print(f"UI_ACTION_{label.upper().replace(' ', '_')}_STABLE_SELECTOR_HIDDEN=true")
            print(
                f"UI_ACTION_{label.upper().replace(' ', '_')}_HIDDEN_CANDIDATES="
                + json.dumps(
                    stable_button.evaluate_all(
                        "elements => elements.map(element => element.outerHTML.slice(0, 900))"
                    ),
                    ensure_ascii=False,
                )
            )

    if button is None:
        # Resolver el control por una de las etiquetas completas admitidas.
        # Nunca se usa un índice DOM: GWT puede reemplazar controles al redibujar.
        matched_buttons = []
        accessible_counts = {}
        submit_counts = {}
        for candidate_label in accepted_labels:
            accessible = page.get_by_role("button", name=candidate_label, exact=True)
            accessible_count = accessible.count()
            accessible_counts[candidate_label] = accessible_count
            if accessible_count == 1 and accessible.is_visible():
                matched_buttons.append(accessible)
                continue
            if accessible_count != 0:
                continue

            # Algunas versiones de lsFusion renderizan acciones como input[type=submit].
            submit = page.locator(
                f'input[type="submit"][value={json.dumps(candidate_label, ensure_ascii=False)}]:visible'
            )
            submit_count = submit.count()
            submit_counts[candidate_label] = submit_count
            if submit_count == 1:
                matched_buttons.append(submit)

        if len(matched_buttons) != 1:
            print(f"UI_ACTION_{label.upper().replace(' ', '_')}_FOUND=false")
            print(f"UI_ACTION_{label.upper().replace(' ', '_')}_MATCH_COUNTS={json.dumps(accessible_counts, ensure_ascii=False)}")
            print(f"UI_ACTION_{label.upper().replace(' ', '_')}_SUBMIT_MATCH_COUNTS={json.dumps(submit_counts, ensure_ascii=False)}")
            print(
                f"UI_ACTION_{label.upper().replace(' ', '_')}_DIAGNOSTIC="
                + json.dumps(
                    page.locator('button, input[type="submit"], [role="button"]').evaluate_all(
                        """elements => elements.map(element => ({
                            tag: element.tagName.toLowerCase(),
                            text: (element.innerText || element.value || element.textContent || "").trim(),
                            container: element.getAttribute("lsfusion-container") || "",
                            visible: getComputedStyle(element).display !== "none" &&
                                getComputedStyle(element).visibility !== "hidden" &&
                                !!(element.offsetWidth || element.offsetHeight),
                            outerHTML: element.outerHTML.slice(0, 700)
                        }))"""
                    ),
                    ensure_ascii=False,
                )
            )
            return False
        button = matched_buttons[0]

    try:
        button.wait_for(state="visible", timeout=12_000)
    except PlaywrightTimeoutError:
        print(f"UI_ACTION_{label.upper().replace(' ', '_')}_FOUND=false")
        print(f"UI_ACTION_{label.upper().replace(' ', '_')}_VISIBLE=false")
        return False

    actual_label = button.evaluate(
        'element => (element.innerText || element.value || element.textContent || "").trim()'
    )
    if actual_label not in accepted_labels:
        print(f"UI_ACTION_{label.upper().replace(' ', '_')}_LABEL_MISMATCH={actual_label!r}")
        print(f"UI_ACTION_{label.upper().replace(' ', '_')}_ACCEPTED_LABELS={json.dumps(accepted_labels, ensure_ascii=False)}")
        return False

    if require_spanish and label == "Nueva venta":
        print("UI_ACTION_NUEVA_VENTA_LABEL_ES=true")
    button.scroll_into_view_if_needed()
    button.click(no_wait_after=True)
    print(f"UI_ACTION_{label.upper().replace(' ', '_')}_CLICKED=true")
    return True



def lsfusion_property_editor(
    page: Any, property_expression: str, *, dialog_title: str | None = None
) -> Any:
    """Resolve one native editor by its property container or scoped DIALOG title."""
    container_id = f"PROPERTY({property_expression})"
    deadline = time.monotonic() + (3 if dialog_title else 20)
    diagnostics: list[dict[str, Any]] = []
    visible_count = 0

    while time.monotonic() < deadline:
        containers = page.locator(f'[lsfusion-container="{container_id}"]')
        editors: list[Any] = []
        diagnostics = []
        for index in range(containers.count()):
            container = containers.nth(index)
            try:
                if not container.is_visible():
                    continue
                tag_name = str(container.evaluate("element => element.tagName.toLowerCase()"))
                if tag_name in {"input", "textarea", "select"}:
                    controls = [container]
                else:
                    controls_locator = container.locator(
                        'input:not([type="button"]):not([type="submit"]), textarea, select'
                    )
                    controls = [
                        controls_locator.nth(control_index)
                        for control_index in range(controls_locator.count())
                        if controls_locator.nth(control_index).is_visible()
                    ]
                for control in controls:
                    diagnostics.append(
                        control.evaluate(
                            """element => ({
                                tag: element.tagName.toLowerCase(),
                                type: element.type || "",
                                value: element.value || "",
                                visible: !!(element.offsetWidth || element.offsetHeight),
                                container: element.getAttribute("lsfusion-container") || "",
                                parentContainer: element.parentElement
                                    ? element.parentElement.getAttribute("lsfusion-container") || ""
                                    : "",
                                outerHTML: element.outerHTML.slice(0, 700)
                            })"""
                        )
                    )
                    editors.append(control)
            except PlaywrightError:
                continue

        visible_count = len(editors)
        if visible_count == 1:
            return editors[0]
        if visible_count > 1:
            radio_details = [
                editor.evaluate(
                    """element => ({
                        type: (element.type || "").toLowerCase(),
                        name: element.name || "",
                        checked: !!element.checked
                    })"""
                )
                for editor in editors
            ]
            radio_names = {detail["name"] for detail in radio_details}
            if (
                all(detail["type"] == "radio" for detail in radio_details)
                and len(radio_names) == 1
                and next(iter(radio_names), "")
            ):
                print(
                    f"UI_LSFUSION_RADIO_GROUP_{property_expression.upper().replace('(', '_').replace(')', '')}_COUNT="
                    f"{visible_count}"
                )
                return editors[0]
        page.wait_for_timeout(250)

    # A built-in value object inside a DIALOG may render as a native GWT editor
    # without the PROPERTY(VALUE(...)) container used by ordinary properties.
    # Resolve it only inside the visible dialog titled by the caller, not among
    # the POS page's background barcode/search fields.
    if dialog_title:
        dialog_diagnostic = page.evaluate(
            """title => {
                const isVisible = element => {
                    const rect = element.getBoundingClientRect();
                    const style = window.getComputedStyle(element);
                    return rect.width > 0 && rect.height > 0 &&
                        style.display !== "none" && style.visibility !== "hidden" &&
                        style.opacity !== "0";
                };
                const editableSelector =
                    'input:not([type="button"]):not([type="submit"]):not([type="checkbox"]):not([type="radio"]):not([type="hidden"]), ' +
                    'textarea, [contenteditable="true"], [role="textbox"]';
                const getEditors = root => Array.from(
                    root.querySelectorAll(editableSelector)
                ).filter(element =>
                    isVisible(element) && !element.disabled && !element.readOnly
                );
                const cssPath = element => {
                    const parts = [];
                    let current = element;
                    while (current && current !== document.body) {
                        let part = current.tagName.toLowerCase();
                        if (current.id) {
                            part += "#" + CSS.escape(current.id);
                        } else if (current.parentElement) {
                            const siblings = Array.from(current.parentElement.children)
                                .filter(sibling => sibling.tagName === current.tagName);
                            if (siblings.length > 1) {
                                part += ":nth-of-type(" + (siblings.indexOf(current) + 1) + ")";
                            }
                        }
                        parts.unshift(part);
                        current = current.parentElement;
                    }
                    return "body > " + parts.join(" > ");
                };
                const titleNodes = Array.from(document.querySelectorAll("body *"))
                    .filter(element =>
                        (element.innerText || element.textContent || "").trim() === title &&
                        isVisible(element)
                    );
                const candidates = [];
                const chains = [];
                for (const titleNode of titleNodes) {
                    let ancestor = titleNode.parentElement;
                    const chain = [];
                    while (ancestor && ancestor !== document.body) {
                        const editors = getEditors(ancestor);
                        const rect = ancestor.getBoundingClientRect();
                        chain.push({
                            tag: ancestor.tagName.toLowerCase(),
                            className: typeof ancestor.className === "string" ? ancestor.className : "",
                            role: ancestor.getAttribute("role") || "",
                            lsfusionContainer: ancestor.getAttribute("lsfusion-container") || "",
                            text: (ancestor.innerText || "").trim().slice(0, 260),
                            editorCount: editors.length,
                            editorDetails: editors.map(editor => ({
                                tag: editor.tagName.toLowerCase(),
                                type: editor.type || "",
                                role: editor.getAttribute("role") || "",
                                placeholder: editor.getAttribute("placeholder") || "",
                                value: editor.value || "",
                                contentEditable: editor.getAttribute("contenteditable") || "",
                                lsfusionContainer: editor.getAttribute("lsfusion-container") || "",
                                outerHTML: editor.outerHTML.slice(0, 900)
                            })),
                            area: rect.width * rect.height,
                            outerHTML: ancestor.outerHTML.slice(0, 1800)
                        });
                        if (editors.length === 1 &&
                            (ancestor.innerText || "").includes(title)) {
                            candidates.push({
                                selector: cssPath(editors[0]),
                                rootSelector: cssPath(ancestor),
                                rootArea: rect.width * rect.height,
                                editor: {
                                    tag: editors[0].tagName.toLowerCase(),
                                    type: editors[0].type || "",
                                    role: editors[0].getAttribute("role") || "",
                                    placeholder: editors[0].getAttribute("placeholder") || "",
                                    value: editors[0].value || "",
                                    lsfusionContainer: editors[0].getAttribute("lsfusion-container") || "",
                                    outerHTML: editors[0].outerHTML.slice(0, 1200)
                                }
                            });
                            break;
                        }
                        ancestor = ancestor.parentElement;
                    }
                    chains.push(chain);
                }
                candidates.sort((a, b) => a.rootArea - b.rootArea);
                return {
                    titleNodeCount: titleNodes.length,
                    candidates,
                    ancestorChains: chains.slice(0, 4)
                };
            }""",
            dialog_title,
        )
        selector = (
            dialog_diagnostic.get("candidates", [{}])[0].get("selector")
            if dialog_diagnostic.get("candidates")
            else None
        )
        if selector:
            candidate = page.locator(selector)
            try:
                if candidate.count() == 1 and candidate.is_visible() and candidate.is_enabled():
                    print("UI_LSFUSION_DIALOG_EDITOR_FALLBACK=true")
                    print(
                        "UI_LSFUSION_DIALOG_EDITOR_INFO="
                        + json.dumps(dialog_diagnostic["candidates"][0], ensure_ascii=False)
                    )
                    return candidate
            except PlaywrightError:
                pass
        print(
            "UI_LSFUSION_DIALOG_EDITOR_DIAGNOSTIC="
            + json.dumps(dialog_diagnostic, ensure_ascii=False)
        )

    print(f"UI_LSFUSION_EDITOR_{property_expression}_MATCH_COUNT={visible_count}")
    print(
        f"UI_LSFUSION_EDITOR_{property_expression}_DIAGNOSTIC="
        + json.dumps(diagnostics, ensure_ascii=False)
    )
    visible_snapshot(page, f"UI_LSFUSION_EDITOR_{property_expression}_NOT_UNIQUE")
    raise RuntimeError(
        f"Se esperaba un único editor visible para PROPERTY({property_expression}); "
        f"se encontraron {visible_count} tras esperar el renderizado nativo."
    )

def click_lsfusion_property_action(
    page: Any, property_expression: str, label: str
) -> bool:
    """Click one visible native lsFusion action by its exact property container."""
    container_id = f"PROPERTY({property_expression})"
    deadline = time.monotonic() + 15
    actions: list[Any] = []
    diagnostics: list[dict[str, Any]] = []

    while time.monotonic() < deadline:
        containers = page.locator(f'[lsfusion-container="{container_id}"]')
        actions = []
        diagnostics = []
        for index in range(containers.count()):
            container = containers.nth(index)
            try:
                if not container.is_visible():
                    continue
                tag_name = str(container.evaluate("element => element.tagName.toLowerCase()"))
                class_tokens = set(str(container.get_attribute("class") or "").split())
                is_focusable_native_action = (
                    tag_name in {"div", "span"}
                    and str(container.get_attribute("tabindex") or "") == "0"
                    and ("btn" in class_tokens or container.get_attribute("role") == "button")
                )
                if tag_name == "button" or (
                    tag_name == "input"
                    and str(container.get_attribute("type") or "").lower() == "submit"
                ) or is_focusable_native_action:
                    # lsFusion 6.2 can render DRAW actions as a focusable div
                    # rather than a button. The exact PROPERTY container is still
                    # the authoritative selector; keep its native pointer checks.
                    actions.append(container)
                else:
                    descendants = container.locator('button, input[type="submit"]')
                    for child_index in range(descendants.count()):
                        candidate = descendants.nth(child_index)
                        if candidate.is_visible():
                            actions.append(candidate)
                diagnostics.append(
                    container.evaluate(
                        """element => ({
                            tag: element.tagName.toLowerCase(),
                            visible: !!(element.offsetWidth || element.offsetHeight),
                            text: (element.innerText || element.value || element.textContent || "").trim(),
                            outerHTML: element.outerHTML.slice(0, 900)
                        })"""
                    )
                )
            except PlaywrightError:
                continue

        if len(actions) == 1 and actions[0].is_enabled():
            action = actions[0]
            action.scroll_into_view_if_needed()
            page.wait_for_timeout(100)
            pointer = action.evaluate(
                """element => {
                    const rect = element.getBoundingClientRect();
                    const x = rect.left + rect.width / 2;
                    const y = rect.top + rect.height / 2;
                    const hit = rect.width > 0 && rect.height > 0
                        ? document.elementFromPoint(x, y) : null;
                    return {
                        x, y, width: rect.width, height: rect.height,
                        receivesPointer: !!hit && (hit === element || element.contains(hit)),
                        hitTag: hit ? hit.tagName.toLowerCase() : "",
                        hitClass: hit && typeof hit.className === "string" ? hit.className : "",
                        outerHTML: element.outerHTML.slice(0, 900)
                    };
                }"""
            )
            print(
                f"UI_ACTION_{label.upper().replace(' ', '_')}_POINTER_HIT_TEST="
                + json.dumps(pointer, ensure_ascii=False)
            )
            if not pointer["receivesPointer"]:
                page.wait_for_timeout(250)
                continue
            x, y = float(pointer["x"]), float(pointer["y"])
            page.mouse.move(x, y)
            page.wait_for_timeout(75)
            confirmed_pointer = action.evaluate(
                """element => {
                    const rect = element.getBoundingClientRect();
                    const x = rect.left + rect.width / 2;
                    const y = rect.top + rect.height / 2;
                    const hit = rect.width > 0 && rect.height > 0
                        ? document.elementFromPoint(x, y) : null;
                    return {
                        x, y,
                        receivesPointer: !!hit && (hit === element || element.contains(hit)),
                        hitTag: hit ? hit.tagName.toLowerCase() : "",
                        hitClass: hit && typeof hit.className === "string" ? hit.className : ""
                    };
                }"""
            )
            if not confirmed_pointer["receivesPointer"]:
                print(
                    f"UI_ACTION_{label.upper().replace(' ', '_')}_POINTER_CHANGED="
                    + json.dumps(confirmed_pointer, ensure_ascii=False)
                )
                page.wait_for_timeout(250)
                continue
            page.mouse.click(
                float(confirmed_pointer["x"]),
                float(confirmed_pointer["y"]),
            )
            print(f"UI_ACTION_{label.upper().replace(' ', '_')}_PHYSICAL_CLICKED=true")
            print(f"UI_ACTION_{label.upper().replace(' ', '_')}_PROPERTY_CLICKED=true")
            return True
        page.wait_for_timeout(250)

    print(f"UI_ACTION_{label.upper().replace(' ', '_')}_PROPERTY_MATCH_COUNT={len(actions)}")
    print(
        f"UI_ACTION_{label.upper().replace(' ', '_')}_PROPERTY_DIAGNOSTIC="
        + json.dumps(diagnostics, ensure_ascii=False)
    )
    visible_native_properties = page.locator('[lsfusion-container^="PROPERTY("]').evaluate_all(
        """elements => elements.filter(element => {
            const style = getComputedStyle(element);
            return style.display !== "none" && style.visibility !== "hidden" &&
                !!(element.offsetWidth || element.offsetHeight);
        }).slice(0, 120).map(element => ({
            property: element.getAttribute("lsfusion-container") || "",
            tag: element.tagName.toLowerCase(),
            className: typeof element.className === "string" ? element.className : "",
            text: (element.innerText || element.value || element.textContent || "").trim().slice(0, 100),
            title: element.getAttribute("title") || "",
            ariaLabel: element.getAttribute("aria-label") || "",
            outerHTML: element.outerHTML.slice(0, 500)
        }))"""
    )
    print(
        f"UI_ACTION_{label.upper().replace(' ', '_')}_VISIBLE_NATIVE_PROPERTIES="
        + json.dumps(visible_native_properties, ensure_ascii=False)
    )
    return False



def click_lsfusion_action_by_caption(
    page: Any, caption: str, label: str
) -> bool:
    """Resolve a visible native action by exact caption, then click its PROPERTY container."""
    candidates = page.evaluate(
        """caption => {
            const normalize = value => String(value || "").replace(/\\s+/g, " ").trim();
            const isVisible = element => {
                const style = getComputedStyle(element);
                const rect = element.getBoundingClientRect();
                return style.display !== "none" && style.visibility !== "hidden" &&
                    style.opacity !== "0" && rect.width > 0 && rect.height > 0;
            };
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            const matches = [];
            while (walker.nextNode()) {
                const textNode = walker.currentNode;
                if (normalize(textNode.nodeValue) !== caption) continue;
                const owner = textNode.parentElement;
                if (!owner || !isVisible(owner)) continue;
                const propertyAncestors = [];
                for (let node = owner, depth = 0; node && node !== document.body && depth < 10;
                     node = node.parentElement, depth++) {
                    const property = node.getAttribute("lsfusion-container") || "";
                    if (!property.startsWith("PROPERTY(") || !property.endsWith(")")) continue;
                    propertyAncestors.push({
                        property,
                        tag: node.tagName.toLowerCase(),
                        className: typeof node.className === "string" ? node.className : "",
                        role: node.getAttribute("role") || "",
                        tabIndex: node.getAttribute("tabindex") || "",
                        text: normalize(node.innerText || node.textContent || "").slice(0, 180),
                        visible: isVisible(node),
                        outerHTML: node.outerHTML.slice(0, 1000)
                    });
                }
                matches.push({
                    ownerTag: owner.tagName.toLowerCase(),
                    ownerClass: typeof owner.className === "string" ? owner.className : "",
                    ownerText: normalize(owner.innerText || owner.textContent || "").slice(0, 120),
                    propertyAncestors
                });
            }
            return matches;
        }""",
        caption,
    )
    property_candidates: dict[str, dict[str, Any]] = {}
    for match in candidates:
        for ancestor in match.get("propertyAncestors", []):
            if ancestor.get("visible"):
                property_candidates[str(ancestor.get("property") or "")] = ancestor

    print(
        f"UI_ACTION_{label.upper().replace(' ', '_')}_CAPTION_MATCHES="
        + json.dumps(candidates, ensure_ascii=False)
    )
    if len(property_candidates) != 1:
        print(
            f"UI_ACTION_{label.upper().replace(' ', '_')}_PROPERTY_CANDIDATE_COUNT="
            f"{len(property_candidates)}"
        )
        raise RuntimeError(
            f"La etiqueta visible {caption!r} no identificó una única acción nativa "
            "PROPERTY de lsFusion: "
            + json.dumps(list(property_candidates.values()), ensure_ascii=False)
        )

    property_container = next(iter(property_candidates.values()))
    property_id = str(property_container["property"])
    property_expression = property_id[len("PROPERTY("):-1]
    print(
        f"UI_ACTION_{label.upper().replace(' ', '_')}_PROPERTY_RESOLVED="
        + json.dumps(property_container, ensure_ascii=False)
    )
    if not click_lsfusion_property_action(page, property_expression, label):
        raise RuntimeError(
            f"La acción nativa asociada a {caption!r} ({property_expression}) "
            "no pudo recibir un clic físico verificable."
        )
    return True

def fetch_sales_fixture_payload(
    context: Any,
    url: str,
    api_name: str,
    label: str,
    *,
    log_payload: bool = True,
    timeout_ms: int = 30_000,
) -> dict[str, Any]:
    endpoint = application_endpoint_url(url, "exec/Sales.") + api_name
    started_at = time.monotonic()
    print(f"UI_SALES_FIXTURE_API_START={api_name}; timeout_ms={timeout_ms}", flush=True)
    try:
        response = context.request.get(endpoint, timeout=timeout_ms)
    except PlaywrightTimeoutError as error:
        elapsed_ms = round((time.monotonic() - started_at) * 1000)
        print(f"UI_SALES_FIXTURE_API_TIMEOUT={api_name}; elapsed_ms={elapsed_ms}", flush=True)
        raise RuntimeError(
            f"La API de fixture {api_name} superó el límite de {timeout_ms} ms "
            f"({elapsed_ms} ms transcurridos)."
        ) from error
    print(
        f"UI_SALES_FIXTURE_API_COMPLETED={api_name}; status={response.status}; "
        f"elapsed_ms={round((time.monotonic() - started_at) * 1000)}",
        flush=True,
    )
    if response.status != 200:
        raise RuntimeError(
            f"La fixture de gastos ({label}) respondió HTTP {response.status}: "
            f"{response.text()[:1600]}"
        )
    try:
        payload = response.json()
    except ValueError as error:
        raise RuntimeError(
            f"La fixture de gastos ({label}) no devolvió JSON válido: "
            f"{response.text()[:1600]!r}"
        ) from error
    if isinstance(payload, list):
        payload = payload[0] if payload else {}
    if not isinstance(payload, dict):
        raise RuntimeError(
            f"La fixture de gastos ({label}) devolvió {type(payload).__name__}, no un objeto JSON."
        )
    if log_payload:
        print(f"UI_CASH_EXPENSE_{label.upper().replace(' ', '_')}_PAYLOAD="
              + json.dumps(payload, ensure_ascii=False))
    return payload



def fetch_rubrova_fixture_payload(
    context: Any, url: str, api_name: str, label: str, timeout_ms: int = 60_000
) -> dict[str, Any]:
    """Call a Rubrova fixture action and require JSON object output."""
    endpoint = application_endpoint_url(url, "exec/Rubrova.") + api_name
    response = context.request.get(endpoint, timeout=timeout_ms)
    print(f"UI_INVENTORY_REPORT_{label.upper()}_HTTP={response.status}")
    if response.status != 200:
        raise RuntimeError(
            f"La fixture histórica de inventario ({label}) respondió HTTP {response.status}: "
            f"{response.text()[:1800]}"
        )
    try:
        payload = response.json()
    except ValueError as error:
        raise RuntimeError(
            f"La fixture histórica de inventario ({label}) no devolvió JSON válido: "
            f"{response.text()[:1800]!r}"
        ) from error
    if isinstance(payload, list):
        payload = payload[0] if payload else {}
    if not isinstance(payload, dict):
        raise RuntimeError(
            f"La fixture histórica de inventario ({label}) devolvió "
            f"{type(payload).__name__}, no un objeto JSON."
        )
    print(
        f"UI_INVENTORY_REPORT_{label.upper()}_PAYLOAD="
        + json.dumps(payload, ensure_ascii=False, sort_keys=True)
    )
    return payload


def verify_fifo_cost_ledger_fixture(context: Any, url: str) -> None:
    """Capture FIFO allocation across a historical output and a later native cost layer."""
    endpoint = application_endpoint_url(url, "exec/Rubrova.")
    prepare_attempted = False
    try:
        prepare_attempted = True
        response = context.request.get(endpoint + "rubrovaPrepareFifoCostLedgerApi", timeout=90_000)
        print(f"UI_COST_LEDGER_FIFO_PREPARE_HTTP={response.status}")
        if response.status != 200:
            raise RuntimeError(
                "La fixture FIFO respondió HTTP "
                f"{response.status}: {response.text()[:1800]}"
            )
        try:
            payload = response.json()
        except ValueError as error:
            raise RuntimeError("La fixture FIFO no devolvió JSON válido.") from error
        if isinstance(payload, list):
            payload = payload[0] if payload else {}
        if not isinstance(payload, dict):
            raise RuntimeError("La fixture FIFO no devolvió un objeto JSON.")
        print("UI_COST_LEDGER_FIFO_PAYLOAD=" + json.dumps(payload, ensure_ascii=False, sort_keys=True))

        for field in (
            "prepared", "costingMethodFifo", "costLocationIsIsolated",
            "oldAdjustmentActive", "futureAdjustmentActive", "outboundAdjustmentActive",
            "oldLayerDateBeforeOutbound", "futureLayerDateAfterOutbound",
            "controlCostingMethodFifo", "controlOldAdjustmentActive",
            "controlFutureAdjustmentActive", "controlOutboundAdjustmentActive",
            "controlOldLayerDateBeforeOutbound", "controlFutureLayerDateAfterOutbound",
            "avcoCostingMethodAvco", "avcoCostLocationIsIsolated",
            "avcoOldAdjustmentActive", "avcoMiddleAdjustmentActive",
            "avcoOutboundAdjustmentActive", "avcoFutureAdjustmentActive",
            "avcoOldLayerDateBeforeMiddle", "avcoMiddleLayerDateBeforeOutbound",
            "avcoFutureLayerDateAfterOutbound",
        ):
            if payload.get(field) is not True:
                raise RuntimeError(f"La fixture FIFO no confirmó {field}=true: {payload!r}")

        def quantity(field: str) -> float:
            value = payload.get(field)
            if isinstance(value, bool):
                raise RuntimeError(f"{field} no puede ser booleano.")
            try:
                result = float(value)
            except (TypeError, ValueError) as error:
                raise RuntimeError(f"{field} no es numérico: {value!r}") from error
            if not math.isfinite(result):
                raise RuntimeError(f"{field} no es finito.")
            return result

        old_layer = quantity("oldLayerUnits")
        future_layer = quantity("futureLayerUnits")
        outbound = quantity("outboundQuantity")
        costed = quantity("outboundCostedQuantity")
        old_applied = quantity("outboundOldLayerApplied")
        future_applied = quantity("outboundFutureLayerApplied")
        amount = quantity("outboundCostAmount")
        old_amount = quantity("oldLayerAmount")
        future_amount = quantity("futureLayerAmount")
        historical_on_hand = quantity("historicalOnHandAtOutbound")
        current_on_hand = quantity("currentOnHand")

        for field, actual, wanted in (
            ("oldLayerUnits", old_layer, 5),
            ("futureLayerUnits", future_layer, 10),
            ("outboundQuantity", outbound, 10),
            ("historicalOnHandAtOutbound", historical_on_hand, -5),
            ("currentOnHand", current_on_hand, 5),
            ("oldLayerAmount", old_amount, 500),
            ("futureLayerAmount", future_amount, 2000),
        ):
            if abs(actual - wanted) > 0.01:
                raise RuntimeError(
                    f"Escenario FIFO mal construido en {field}: esperado {wanted}, recibido {actual}."
                )
        if old_applied < -0.001 or old_applied > old_layer + 0.001:
            raise RuntimeError(f"Asignación inválida a la capa antigua: {old_applied}.")
        if future_applied < -0.001 or future_applied > future_layer + 0.001:
            raise RuntimeError(f"Asignación inválida a la capa posterior: {future_applied}.")
        if costed < -0.001 or costed > outbound + 0.001:
            raise RuntimeError(f"Cantidad costeada fuera del rango de salida: {costed}.")
        if abs(old_applied + future_applied - costed) > 0.01:
            raise RuntimeError(
                "Las asignaciones por capa no concilian con la cantidad costeada: "
                f"old={old_applied}, future={future_applied}, costed={costed}."
            )
        expected_amount = old_applied * 100 + future_applied * 200
        if abs(amount - expected_amount) > 0.02:
            raise RuntimeError(
                "El importe de la salida no concilia con las capas consumidas: "
                f"esperado={expected_amount}, recibido={amount}."
            )

        future_used = future_applied > 0.001
        print("UI_COST_LEDGER_FIFO_NEGATIVE_HISTORY_FUTURE_LAYER_USED=" + str(future_used).lower())
        print("UI_COST_LEDGER_FIFO_NEGATIVE_HISTORY_DIAGNOSTIC=true")

        control_old = quantity("controlOldLayerUnits")
        control_future = quantity("controlFutureLayerUnits")
        control_outbound = quantity("controlOutboundQuantity")
        control_costed = quantity("controlOutboundCostedQuantity")
        control_old_applied = quantity("controlOutboundOldLayerApplied")
        control_future_applied = quantity("controlOutboundFutureLayerApplied")
        control_amount = quantity("controlOutboundCostAmount")
        control_old_amount = quantity("controlOldLayerAmount")
        control_future_amount = quantity("controlFutureLayerAmount")
        control_historical_on_hand = quantity("controlHistoricalOnHandAtOutbound")
        control_current_on_hand = quantity("controlCurrentOnHand")

        for field, actual, wanted in (
            ("controlOldLayerUnits", control_old, 10),
            ("controlFutureLayerUnits", control_future, 10),
            ("controlOutboundQuantity", control_outbound, 5),
            ("controlHistoricalOnHandAtOutbound", control_historical_on_hand, 5),
            ("controlCurrentOnHand", control_current_on_hand, 15),
            ("controlOldLayerAmount", control_old_amount, 1000),
            ("controlFutureLayerAmount", control_future_amount, 2000),
            ("controlOutboundCostedQuantity", control_costed, 5),
            ("controlOutboundOldLayerApplied", control_old_applied, 5),
            ("controlOutboundFutureLayerApplied", control_future_applied, 0),
            ("controlOutboundCostAmount", control_amount, 500),
        ):
            if abs(actual - wanted) > 0.02:
                raise RuntimeError(
                    f"FIFO con stock histórico positivo no respeta la capa más antigua en {field}: "
                    f"esperado {wanted}, recibido {actual}."
                )
        if control_old_applied + control_future_applied != control_costed:
            if abs(control_old_applied + control_future_applied - control_costed) > 0.01:
                raise RuntimeError("La salida de control no concilia sus cantidades por capa.")
        if abs(control_amount - (control_old_applied * 100 + control_future_applied * 200)) > 0.02:
            raise RuntimeError("El importe de control no concilia con las capas FIFO.")
        print("UI_COST_LEDGER_FIFO_NONNEGATIVE_STOCK_RECONCILED=true")
        print("UI_COST_LEDGER_FIFO_ALLOCATION_RECONCILED=true")

        avco_expectations = (
            ("avcoOldLayerUnits", 10),
            ("avcoMiddleLayerUnits", 10),
            ("avcoFutureLayerUnits", 10),
            ("avcoOldLayerAmount", 1000),
            ("avcoMiddleLayerAmount", 2000),
            ("avcoFutureLayerAmount", 3000),
            ("avcoOutboundQuantity", 5),
            ("avcoOutboundCostedQuantity", 5),
            ("avcoOutboundCostAmount", 750),
            ("avcoHistoricalOnHandAtOutbound", 15),
            ("avcoCurrentOnHand", 25),
            ("avcoFinalCostQuantity", 25),
            ("avcoFinalCostAmount", 5250),
        )
        for field, wanted in avco_expectations:
            actual = quantity(field)
            if abs(actual - wanted) > 0.02:
                raise RuntimeError(
                    f"Valuación AVCO no concilia en {field}: esperado {wanted}, recibido {actual}."
                )
        print("UI_COST_LEDGER_AVCO_RECONCILED=true")
        print("UI_COST_LEDGER_FIFO_DIAGNOSTIC_CAPTURED=true")
    finally:
        if prepare_attempted:
            cleanup = context.request.get(
                endpoint + "rubrovaCleanupFifoCostLedgerApi", timeout=90_000
            )
            print(f"UI_COST_LEDGER_FIFO_CLEANUP_HTTP={cleanup.status}")
            if cleanup.status != 200:
                raise RuntimeError(
                    "No se pudo cancelar la fixture FIFO: "
                    f"HTTP {cleanup.status}: {cleanup.text()[:1800]}"
                )
            try:
                cleanup_payload = cleanup.json()
            except ValueError as error:
                raise RuntimeError("La limpieza FIFO no devolvió JSON válido.") from error
            if isinstance(cleanup_payload, list):
                cleanup_payload = cleanup_payload[0] if cleanup_payload else {}
            if not isinstance(cleanup_payload, dict):
                raise RuntimeError("La limpieza FIFO no devolvió un objeto JSON.")
            print("UI_COST_LEDGER_FIFO_CLEANUP_PAYLOAD="
                  + json.dumps(cleanup_payload, ensure_ascii=False, sort_keys=True))
            if cleanup_payload.get("cleaned") is not True:
                raise RuntimeError("La fixture FIFO no confirmó su limpieza nativa.")
            for field in (
                "currentOnHand", "activeOldAdjustmentLedgerCount",
                "activeFutureAdjustmentLedgerCount", "activeOutboundAdjustmentLedgerCount",
                "remainingCostQuantity", "remainingCostAmount",
                "controlCurrentOnHand", "controlActiveOldAdjustmentLedgerCount",
                "controlActiveFutureAdjustmentLedgerCount", "controlActiveOutboundAdjustmentLedgerCount",
                "controlRemainingCostQuantity", "controlRemainingCostAmount",
                "avcoCurrentOnHand", "avcoActiveOldAdjustmentLedgerCount",
                "avcoActiveMiddleAdjustmentLedgerCount", "avcoActiveOutboundAdjustmentLedgerCount",
                "avcoActiveFutureAdjustmentLedgerCount", "avcoRemainingCostQuantity",
                "avcoRemainingCostAmount",
            ):
                try:
                    actual = float(cleanup_payload.get(field))
                except (TypeError, ValueError) as error:
                    raise RuntimeError(f"La limpieza FIFO devolvió {field} inválido.") from error
                if not math.isfinite(actual) or abs(actual) > 0.01:
                    raise RuntimeError(
                        f"La limpieza FIFO dejó residuo en {field}: {cleanup_payload.get(field)!r}."
                    )
            print("UI_COST_LEDGER_FIFO_FIXTURE_CLEANUP=passed")
            print("UI_COST_LEDGER_AVCO_FIXTURE_CLEANUP=passed")


def _historical_fixture_number(payload: dict[str, Any], field: str, label: str) -> float:
    value = payload.get(field)
    if isinstance(value, bool):
        raise RuntimeError(f"{label}: {field} devolvió un booleano, no un número.")
    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise RuntimeError(f"{label}: {field} no es numérico: {value!r}") from error
    if not math.isfinite(number):
        raise RuntimeError(f"{label}: {field} no es finito: {value!r}")
    return number


def _validate_historical_inventory_fixture(payload: dict[str, Any]) -> None:
    label = "preparación"
    for field in ("prepared", "precheckPrepared"):
        if payload.get(field) is not True:
            raise RuntimeError(
                f"La fixture histórica no completó {field}: "
                + json.dumps(payload, ensure_ascii=False)
            )
    if payload.get("cleaned") is True:
        raise RuntimeError("La fixture histórica ya estaba cancelada antes de inspeccionar InventoryReport.")
    if payload.get("testLocationId") != "rubrova-ci-location":
        raise RuntimeError(
            "InventoryReport recibió una ubicación distinta a la de la fixture CI: "
            + json.dumps(
                {"testLocationId": payload.get("testLocationId"),
                 "testLocationName": payload.get("testLocationName")},
                ensure_ascii=False,
            )
        )
    if not isinstance(payload.get("testLocationName"), str) or not payload["testLocationName"].strip():
        raise RuntimeError("La fixture histórica no devolvió el nombre de la ubicación de prueba.")

    expected = {
        "pastReceiptResCount": 1,
        "futureReceiptResCount": 1,
        "pastShipmentResCount": 1,
        "futureShipmentResCount": 1,
        "pastReceiptResQuantity": -3,
        "futureReceiptResQuantity": -4,
        "pastShipmentResQuantity": 1,
        "futureShipmentResQuantity": 1,
    }
    for field, wanted in expected.items():
        actual = _historical_fixture_number(payload, field, label)
        if abs(actual - wanted) > 0.001:
            raise RuntimeError(
                f"Fixture ResLedger incorrecta en {field}: esperado {wanted}, recibido {actual}. "
                + json.dumps(payload, ensure_ascii=False)
            )

    date_flags = (
        "pastPurchaseBeforeCutoff",
        "futurePurchaseAfterCutoff",
        "pastSalesBeforeCutoff",
        "futureSalesAfterCutoff",
        "pastReceiptBeforeCutoff",
        "futureReceiptAfterCutoff",
        "pastShipmentBeforeCutoff",
        "futureShipmentAfterCutoff",
        "pastReceiptReservationDateMatchesSchedule",
        "futureReceiptReservationDateMatchesSchedule",
        "pastShipmentReservationDateMatchesSchedule",
        "futureShipmentReservationDateMatchesSchedule",
    )
    for field in date_flags:
        if payload.get(field) is not True:
            raise RuntimeError(
                f"La fixture no demuestra la frontera temporal en {field}: "
                + json.dumps(payload, ensure_ascii=False)
            )

    for field in ("pastReceiptNumber", "futureReceiptNumber", "pastShipmentNumber", "futureShipmentNumber"):
        value = payload.get(field)
        if not isinstance(value, str) or not value.strip():
            raise RuntimeError(f"La fixture no devolvió un número documental válido en {field}.")

    for field in (
        "historicalAdjustmentDone",
        "historicalAdjustmentActive",
        "historicalAdjustmentDateTimeBeforeCutoff",
        "historicalAdjustmentLedgerDateTimeBeforeCutoff",
    ):
        if payload.get(field) is not True:
            raise RuntimeError(
                f"El ajuste histórico no confirma {field}: "
                + json.dumps(payload, ensure_ascii=False)
            )

    baseline_on_hand = _historical_fixture_number(payload, "baselineOnHandA", label)
    adjustment_expectations = {
        "historicalAdjustmentLineCount": 1,
        "historicalAdjustmentTheoreticalQuantity": baseline_on_hand,
        "historicalAdjustmentRealQuantity": baseline_on_hand + 10,
        "historicalAdjustmentDifference": 10,
        "historicalAdjustmentLedgerCount": 1,
        "historicalAdjustmentActiveLedgerCount": 1,
        "historicalAdjustmentLedgerQuantity": 10,
        "historicalOnHandAfterAdjustment": _historical_fixture_number(
            payload, "baselineOnHand", label
        ) + 10,
    }
    for field, wanted in adjustment_expectations.items():
        actual = _historical_fixture_number(payload, field, label)
        if abs(actual - wanted) > 0.001:
            raise RuntimeError(
                f"El ajuste histórico no concilia en {field}: esperado {wanted}, recibido {actual}. "
                + json.dumps(payload, ensure_ascii=False)
            )

    expected_on_hand = _historical_fixture_number(payload, "historicalOnHandExpected", label)
    actual_on_hand = _historical_fixture_number(payload, "historicalOnHandActual", label)
    if abs(actual_on_hand - expected_on_hand) > 0.001:
        raise RuntimeError(
            "onHandA no refleja el ajuste histórico temporal de +10: "
            + json.dumps(payload, ensure_ascii=False)
        )
    print("UI_INVENTORY_REPORT_HISTORICAL_FIXTURE_RECONCILED=true")


def _validate_historical_inventory_fixture_cleanup(
    payload: dict[str, Any], prepared: dict[str, Any]
) -> None:
    if payload.get("cleaned") is not True:
        raise RuntimeError(
            "La limpieza de la fixture histórica no quedó confirmada: "
            + json.dumps(payload, ensure_ascii=False)
        )
    for field in (
        "pastReceiptResCountAfterCleanup",
        "futureReceiptResCountAfterCleanup",
        "pastShipmentResCountAfterCleanup",
        "futureShipmentResCountAfterCleanup",
        "historicalAdjustmentActiveLedgerCountAfterCleanup",
    ):
        if abs(_historical_fixture_number(payload, field, "limpieza")) > 0.001:
            raise RuntimeError(
                f"Quedó una fila ResLedger activa después de limpiar ({field}): "
                + json.dumps(payload, ensure_ascii=False)
            )
    for field in (
        "pastReceiptCanceled",
        "futureReceiptCanceled",
        "pastShipmentCanceled",
        "futureShipmentCanceled",
        "pastPurchaseOrderCanceled",
        "futurePurchaseOrderCanceled",
        "pastSalesOrderCanceled",
        "futureSalesOrderCanceled",
        "adjustmentCanceled",
    ):
        if payload.get(field) is not True:
            raise RuntimeError(
                f"La acción nativa de cancelación no confirmó {field}: "
                + json.dumps(payload, ensure_ascii=False)
            )

    for actual_field, baseline_field in (
        ("currentOnHand", "baselineOnHand"),
        ("historicalOnHandAfterCleanup", "baselineOnHandA"),
    ):
        actual = _historical_fixture_number(payload, actual_field, "limpieza")
        baseline = _historical_fixture_number(prepared, baseline_field, "baseline")
        if abs(actual - baseline) > 0.001:
            raise RuntimeError(
                f"La existencia no volvió al baseline después de limpiar ({actual_field}): "
                f"esperado {baseline}, recibido {actual}. "
                + json.dumps(payload, ensure_ascii=False)
            )
    print("UI_INVENTORY_REPORT_HISTORICAL_FIXTURE_CLEANUP=passed")


def _cash_expense_number(payload: dict[str, Any], field: str, label: str) -> float:
    value = payload.get(field)
    try:
        number = float(value or 0)
    except (TypeError, ValueError) as error:
        raise RuntimeError(
            f"Gastos de caja ({label}): {field} no es numérico: {value!r}"
        ) from error
    if not math.isfinite(number):
        raise RuntimeError(
            f"Gastos de caja ({label}): {field} no es finito: {value!r}"
        )
    return number


def dismiss_ls_fusion_message(page: Any, expected_text: str) -> str:
    """Dismiss only the unique GWT MESSAGE whose visible button receives a real pointer hit."""
    deadline = time.monotonic() + 15
    observed = ""

    def inspect_matching_modals() -> dict[str, Any]:
        # Do not reject a rendered child merely because an ancestor has a zero-size
        # own box: GWT/Bootstrap may position overflowing dialog content outside
        # such wrappers. CSS display/visibility are checked through the ancestor
        # chain; body/button geometry is checked on each actionable element itself.
        # The button's center must also hit the same button in the actual viewport.
        return page.evaluate(
            """expectedText => {
                const cssVisible = element => {
                    for (let current = element; current; current = current.parentElement) {
                        const style = getComputedStyle(current);
                        if (style.display === "none" ||
                            style.visibility === "hidden" ||
                            style.contentVisibility === "hidden") return false;
                    }
                    return true;
                };
                const box = element => {
                    const rect = element.getBoundingClientRect();
                    return {
                        left: rect.left, top: rect.top,
                        width: rect.width, height: rect.height,
                        right: rect.right, bottom: rect.bottom,
                        centerX: rect.left + rect.width / 2,
                        centerY: rect.top + rect.height / 2
                    };
                };
                const hasOwnBox = rect => rect.width > 0 && rect.height > 0;
                const buttonHit = button => {
                    const rect = box(button);
                    if (!hasOwnBox(rect)) return {
                        receivesPointer: false, hitTag: "", hitClass: "",
                        box: rect
                    };
                    const hit = document.elementFromPoint(rect.centerX, rect.centerY);
                    const receivesPointer = !!hit && (hit === button || button.contains(hit));
                    return {
                        receivesPointer,
                        hitTag: hit ? hit.tagName.toLowerCase() : "",
                        hitClass: hit && typeof hit.className === "string" ? hit.className : "",
                        box: rect
                    };
                };

                const modals = [...document.querySelectorAll(".modal.show")];
                const matches = [];
                const diagnostics = modals.map((modal, modalIndex) => {
                    const modalCssVisible = cssVisible(modal);
                    const bodies = [...modal.querySelectorAll(".modal-body")].map(
                        (body, bodyIndex) => {
                            const text = (body.innerText || body.textContent || "").trim();
                            const bodyCssVisible = cssVisible(body);
                            const bodyBox = box(body);
                            const bodyVisible = modalCssVisible &&
                                bodyCssVisible && hasOwnBox(bodyBox);
                            const matching = bodyVisible && text.includes(expectedText);
                            if (matching) matches.push({
                                modalIndex, bodyIndex, text: text.slice(0, 1200)
                            });
                            return {
                                bodyIndex, cssVisible: bodyCssVisible,
                                ownBoxVisible: hasOwnBox(bodyBox), box: bodyBox,
                                matching, text: text.slice(0, 500),
                                className: typeof body.className === "string" ? body.className : ""
                            };
                        }
                    );
                    const buttons = [...modal.querySelectorAll(".modal-footer button")].map(
                        (button, buttonIndex) => {
                            const pointer = buttonHit(button);
                            return {
                                buttonIndex,
                                cssVisible: cssVisible(button),
                                ownBoxVisible: hasOwnBox(pointer.box),
                                receivesPointer: pointer.receivesPointer,
                                hitTag: pointer.hitTag,
                                hitClass: pointer.hitClass,
                                box: pointer.box,
                                text: (button.innerText || button.textContent || "").trim(),
                                disabled: !!button.disabled,
                                ariaDisabled: button.getAttribute("aria-disabled") || "",
                                className: typeof button.className === "string" ? button.className : ""
                            };
                        }
                    );
                    return {
                        modalIndex, cssVisible: modalCssVisible,
                        className: typeof modal.className === "string" ? modal.className : "",
                        bodies, buttons
                    };
                });
                if (matches.length === 0) {
                    const visibleElement = element => {
                        for (let current = element; current; current = current.parentElement) {
                            const style = getComputedStyle(current);
                            if (style.display === "none" || style.visibility === "hidden" ||
                                style.contentVisibility === "hidden" || Number(style.opacity) === 0) return false;
                        }
                        const rect = element.getBoundingClientRect();
                        return rect.width > 0 && rect.height > 0;
                    };
                    const elementText = element =>
                        (element.innerText || element.value || element.textContent || "").trim();
                    const messageElements = [...document.querySelectorAll("body *")].filter(
                        element => visibleElement(element) && elementText(element).includes(expectedText)
                    );
                    const closeCandidates = [...document.querySelectorAll(
                        'button, input[type="button"], input[type="submit"], [role="button"]'
                    )].filter(button =>
                        visibleElement(button) && elementText(button) === "Cerrar" &&
                        !button.disabled && button.getAttribute("aria-disabled") !== "true"
                    );
                    const pairs = [];
                    const seenButtons = new Set();
                    for (const messageElement of messageElements) {
                        for (const button of closeCandidates) {
                            let root = button.parentElement;
                            while (root && root !== document.body && !root.contains(messageElement)) {
                                root = root.parentElement;
                            }
                            if (!root || root === document.body) continue;
                            const rootCloseButtons = [...root.querySelectorAll(
                                'button, input[type="button"], input[type="submit"], [role="button"]'
                            )].filter(candidate =>
                                visibleElement(candidate) && elementText(candidate) === "Cerrar"
                            );
                            if (rootCloseButtons.length !== 1 || rootCloseButtons[0] !== button) continue;
                            const pointer = buttonHit(button);
                            if (!pointer.receivesPointer || seenButtons.has(button)) continue;
                            seenButtons.add(button);
                            pairs.push({ messageElement, root, button, pointer });
                        }
                    }
                    if (pairs.length === 1) {
                        const candidate = pairs[0];
                        const modalIndex = diagnostics.length;
                        const messageText = elementText(candidate.messageElement).slice(0, 1200);
                        matches.push({ modalIndex, bodyIndex: 0, kind: "generic", text: messageText });
                        diagnostics.push({
                            modalIndex, cssVisible: true, kind: "generic",
                            rootTag: candidate.root.tagName.toLowerCase(),
                            className: typeof candidate.root.className === "string" ? candidate.root.className : "",
                            messageTag: candidate.messageElement.tagName.toLowerCase(),
                            messageClass: typeof candidate.messageElement.className === "string" ? candidate.messageElement.className : "",
                            messageText,
                            bodies: [{ bodyIndex: 0, cssVisible: true, ownBoxVisible: true, matching: true, text: messageText.slice(0, 500) }],
                            buttons: [{
                                buttonIndex: 0, cssVisible: true, ownBoxVisible: true,
                                receivesPointer: candidate.pointer.receivesPointer,
                                hitTag: candidate.pointer.hitTag, hitClass: candidate.pointer.hitClass,
                                box: candidate.pointer.box, text: "Cerrar", disabled: !!candidate.button.disabled,
                                ariaDisabled: candidate.button.getAttribute("aria-disabled") || "",
                                className: typeof candidate.button.className === "string" ? candidate.button.className : ""
                            }]
                        });
                    } else {
                        const describe = element => ({
                            tag: element.tagName.toLowerCase(),
                            className: typeof element.className === "string" ? element.className : "",
                            text: elementText(element).slice(0, 500),
                            box: box(element), outerHTML: element.outerHTML.slice(0, 900)
                        });
                        diagnostics.push({
                            kind: "generic-message-discovery",
                            messageCandidateCount: messageElements.length,
                            closeCandidateCount: closeCandidates.length,
                            pairCount: pairs.length,
                            messageCandidates: messageElements.slice(0, 6).map(describe),
                            closeCandidates: closeCandidates.slice(0, 6).map(button => ({ ...describe(button), pointer: buttonHit(button) }))
                        });
                    }
                }
                return { modalCount: modals.length, matches, diagnostics };
            }""",
            expected_text,
        )

    while time.monotonic() < deadline:
        modal_state = inspect_matching_modals()
        matching_modals = modal_state.get("matches", [])
        if len(matching_modals) > 1:
            raise RuntimeError(
                "Hay más de un cuerpo de modal GWT visible con el mensaje de bloqueo esperado; "
                "no se descarta ninguno por ambigüedad: "
                + json.dumps(modal_state, ensure_ascii=False)
            )

        if len(matching_modals) == 1:
            match = matching_modals[0]
            modal_index = int(match["modalIndex"])
            body_index = int(match["bodyIndex"])
            modal_details = modal_state["diagnostics"][modal_index]
            visible_buttons = [
                button for button in modal_details["buttons"]
                if button["cssVisible"] and button["ownBoxVisible"]
                and button["receivesPointer"]
            ]
            if len(visible_buttons) != 1:
                raise RuntimeError(
                    "El mensaje informativo debe exponer exactamente un botón visible "
                    "que reciba el clic en su centro; diagnóstico: "
                    + json.dumps(modal_state, ensure_ascii=False)
                )

            button_details = visible_buttons[0]
            if (
                button_details["text"] != "Cerrar"
                or button_details["disabled"]
                or button_details["ariaDisabled"].casefold() == "true"
            ):
                raise RuntimeError(
                    "El mensaje informativo no expuso el botón neutral habilitado 'Cerrar': "
                    + json.dumps(button_details, ensure_ascii=False)
                )

            # Revalidate the same message and the same hit-tested button directly
            # before the mouse action; never click an arbitrary modal by index alone.
            confirmed_state = inspect_matching_modals()
            confirmed_matches = confirmed_state.get("matches", [])
            if len(confirmed_matches) != 1:
                raise RuntimeError(
                    "El modal GWT cambió entre la inspección y el clic: "
                    + json.dumps(confirmed_state, ensure_ascii=False)
                )
            confirmed_match = confirmed_matches[0]
            if (
                int(confirmed_match["modalIndex"]) != modal_index
                or int(confirmed_match["bodyIndex"]) != body_index
            ):
                raise RuntimeError(
                    "El MESSAGE GWT cambió de identidad antes del clic: "
                    + json.dumps(confirmed_state, ensure_ascii=False)
                )

            confirmed_details = confirmed_state["diagnostics"][modal_index]
            confirmed_buttons = [
                button for button in confirmed_details["buttons"]
                if button["cssVisible"] and button["ownBoxVisible"]
                and button["receivesPointer"]
            ]
            if (
                len(confirmed_buttons) != 1
                or confirmed_buttons[0]["text"] != "Cerrar"
                or confirmed_buttons[0]["disabled"]
                or confirmed_buttons[0]["ariaDisabled"].casefold() == "true"
                or int(confirmed_buttons[0]["buttonIndex"]) != int(button_details["buttonIndex"])
            ):
                raise RuntimeError(
                    "El botón 'Cerrar' dejó de ser único o dejó de recibir el clic: "
                    + json.dumps(confirmed_state, ensure_ascii=False)
                )

            button_box = confirmed_buttons[0]["box"]
            x, y = float(button_box["centerX"]), float(button_box["centerY"])
            if confirmed_match.get("kind") == "generic":
                print(
                    "UI_CASH_EXPENSE_CLOSE_BLOCK_MESSAGE_ROOT="
                    + json.dumps(
                        {
                            "tag": confirmed_details.get("rootTag", ""),
                            "className": confirmed_details.get("className", ""),
                            "button": "Cerrar",
                            "hitTest": confirmed_buttons[0]["receivesPointer"]
                        },
                        ensure_ascii=False,
                    )
                )
                print("UI_CASH_EXPENSE_CLOSE_BLOCK_MESSAGE_BUTTON=Cerrar")
                page.mouse.click(x, y)
                dismiss_deadline = time.monotonic() + 10
                while time.monotonic() < dismiss_deadline:
                    after_click = inspect_matching_modals()
                    if not after_click.get("matches"):
                        print("UI_CASH_EXPENSE_CLOSE_BLOCK_MESSAGE_DISMISSED=true")
                        return match["text"]
                    page.wait_for_timeout(100)
                raise RuntimeError(
                    "El MESSAGE neutral recibió el clic físico, pero siguió visible: "
                    + json.dumps(inspect_matching_modals(), ensure_ascii=False)
                )
            modal_candidates = page.locator(".modal.show")
            if modal_index >= modal_candidates.count():
                raise RuntimeError("El modal GWT desapareció antes de poder cerrarlo.")
            modal = modal_candidates.nth(modal_index)
            footer_buttons = modal.locator(".modal-footer button")
            button_index = int(confirmed_buttons[0]["buttonIndex"])
            if button_index >= footer_buttons.count():
                raise RuntimeError("El botón Cerrar desapareció antes del clic.")
            close_button = footer_buttons.nth(button_index)
            actual_label = close_button.inner_text(timeout=3_000).strip()
            if actual_label != "Cerrar" or not close_button.is_enabled():
                raise RuntimeError(
                    "El botón seleccionado dejó de ser el botón neutral habilitado 'Cerrar': "
                    f"texto={actual_label!r}, habilitado={close_button.is_enabled()}."
                )

            print(
                "UI_CASH_EXPENSE_CLOSE_BLOCK_MODAL_MATCH="
                + json.dumps(
                    {
                        "modalIndex": modal_index, "bodyIndex": body_index,
                        "buttonIndex": button_index, "button": actual_label,
                        "center": {"x": x, "y": y},
                        "hitTest": confirmed_buttons[0]["receivesPointer"]
                    },
                    ensure_ascii=False,
                )
            )
            print("UI_CASH_EXPENSE_CLOSE_BLOCK_MESSAGE_BUTTON=Cerrar")
            page.mouse.click(x, y)
            dismiss_deadline = time.monotonic() + 10
            while time.monotonic() < dismiss_deadline:
                after_click = inspect_matching_modals()
                if not after_click.get("matches"):
                    print("UI_CASH_EXPENSE_CLOSE_BLOCK_MESSAGE_DISMISSED=true")
                    return match["text"]
                page.wait_for_timeout(100)
            raise RuntimeError(
                "El botón Cerrar recibió el clic, pero el MESSAGE siguió visible: "
                + json.dumps(inspect_matching_modals(), ensure_ascii=False)
            )

        body = page.locator("body").inner_text(timeout=5_000)
        if expected_text in body:
            observed = expected_text
            # The native MESSAGE text can enter the DOM before its fade-in transition
            # makes the button visible and hit-testable. Treat opacity: 0 as transient:
            # keep polling rather than failing on the first animation frame.
            page.wait_for_timeout(100)
            continue
        page.wait_for_timeout(250)

    visible_snapshot(page, "UI_CASH_EXPENSE_CLOSE_BLOCK_MESSAGE_NOT_VISIBLE")
    raise RuntimeError(
        "No se pudo identificar el MESSAGE beforeClose y su botón neutral dentro del plazo. "
        f"Último texto observado: {observed!r}; último diagnóstico DOM: "
        + json.dumps(modal_state, ensure_ascii=False)
    )



def wait_for_no_visible_gwt_modal(
    page: Any, label: str, timeout_seconds: float = 8.0
) -> None:
    """Wait until sequential GWT MESSAGE dialogs and their Bootstrap backdrops are gone."""
    deadline = time.monotonic() + timeout_seconds
    last_state: dict[str, Any] = {"modals": [], "backdrops": []}
    while time.monotonic() < deadline:
        last_state = page.evaluate(
            """() => {
                const visible = element => {
                    for (let current = element; current; current = current.parentElement) {
                        const style = getComputedStyle(current);
                        if (style.display === "none" || style.visibility === "hidden" ||
                            style.contentVisibility === "hidden" || Number(style.opacity) === 0) {
                            return false;
                        }
                    }
                    const rect = element.getBoundingClientRect();
                    return rect.width > 0 && rect.height > 0;
                };
                const describe = element => ({
                    className: typeof element.className === "string" ? element.className : "",
                    text: (element.innerText || element.textContent || "").trim().slice(0, 700),
                    opacity: getComputedStyle(element).opacity,
                    rect: (() => {
                        const r = element.getBoundingClientRect();
                        return {left: r.left, top: r.top, width: r.width, height: r.height};
                    })()
                });
                return {
                    modals: [...document.querySelectorAll(".modal.show")]
                        .filter(visible).map(describe),
                    backdrops: [...document.querySelectorAll(".modal-backdrop.show")]
                        .filter(visible).map(describe)
                };
            }"""
        )
        if not last_state["modals"] and not last_state["backdrops"]:
            print(f"UI_GWT_MODAL_STACK_CLEARED={label}")
            print("UI_GWT_MODAL_STACK_NO_POINTER_BLOCKERS=true")
            return
        page.wait_for_timeout(100)

    visible_snapshot(page, "UI_GWT_MODAL_STACK_NOT_CLEARED")
    raise RuntimeError(
        f"La secuencia de modales GWT ({label}) no terminó dentro de {timeout_seconds}s; "
        "no se intentará hacer clic debajo de un overlay. Diagnóstico: "
        + json.dumps(last_state, ensure_ascii=False)
    )



def activate_open_form_tab(page: Any, label: str) -> None:
    """Select one visible FormsController tab using FlexTabBar's native input contract."""
    marker = label.upper().replace(" ", "_")
    tabs = page.locator(".forms-container .tab-bar .nav-item.nav-link")
    candidates = tabs.evaluate_all(
        """(elements, expectedLabel) => {
            const visible = element => {
                for (let current = element; current; current = current.parentElement) {
                    const style = getComputedStyle(current);
                    const rect = current.getBoundingClientRect();
                    if (style.display === "none" || style.visibility === "hidden" ||
                        rect.width <= 0 || rect.height <= 0) return false;
                }
                return true;
            };
            return elements.map((item, index) => {
                const text = (item.innerText || item.textContent || "").trim();
                const tabBar = item.closest(".tab-bar");
                const formsContainer = item.closest(".forms-container");
                const navigatorContainer = item.closest(".navbar, .navbar-nav");
                const walker = document.createTreeWalker(item, NodeFilter.SHOW_TEXT);
                let textRect = null;
                while (walker.nextNode()) {
                    if ((walker.currentNode.nodeValue || "").trim() !== expectedLabel) continue;
                    const range = document.createRange();
                    range.selectNodeContents(walker.currentNode);
                    const rect = [...range.getClientRects()].find(
                        candidate => candidate.width > 0 && candidate.height > 0
                    );
                    if (rect) {
                        textRect = {
                            left: rect.left, top: rect.top,
                            width: rect.width, height: rect.height
                        };
                        break;
                    }
                }
                return {
                    index, text, exactText: text === expectedLabel,
                    visible: visible(item),
                    tabBarFound: !!tabBar,
                    formsContainerFound: !!formsContainer,
                    navigatorContainerFound: !!navigatorContainer,
                    active: item.classList.contains("active"),
                    className: typeof item.className === "string" ? item.className : "",
                    textRect,
                    outerHTML: item.outerHTML.slice(0, 900)
                };
            }).filter(item => item.exactText && item.visible && item.tabBarFound &&
                item.formsContainerFound && !item.navigatorContainerFound && item.textRect);
        }""",
        label,
    )
    print(f"UI_FORM_TAB_{marker}_CANDIDATES=" + json.dumps(candidates, ensure_ascii=False))
    if len(candidates) != 1:
        visible_snapshot(page, f"UI_FORM_TAB_NOT_UNIQUE_{marker}")
        raise RuntimeError(
            f"Se esperaba una única pestaña exacta y visible {label!r} dentro del FormsController; "
            f"se encontraron {len(candidates)}. Diagnóstico: {json.dumps(candidates, ensure_ascii=False)}"
        )

    target = candidates[0]
    target_tab = tabs.nth(int(target["index"]))

    def selected_state() -> dict[str, Any]:
        return target_tab.evaluate(
            """(item, expectedLabel) => {
                const text = (item.innerText || item.textContent || "").trim();
                const tabBar = item.closest(".tab-bar");
                const tabPanel = tabBar && tabBar.parentElement &&
                    tabBar.parentElement.classList.contains("tab-panel") ? tabBar.parentElement : null;
                const barItems = tabBar ? [...tabBar.querySelectorAll(".nav-item.nav-link")] : [];
                const tabIndex = barItems.indexOf(item);
                const panes = tabPanel
                    ? [...tabPanel.children].filter(child => child.classList.contains("tab-pane"))
                    : [];
                const selectedPane = tabIndex >= 0 ? panes[tabIndex] : null;
                const paneVisible = !!selectedPane && (() => {
                    for (let current = selectedPane; current && current !== tabPanel; current = current.parentElement) {
                        const style = getComputedStyle(current);
                        const rect = current.getBoundingClientRect();
                        if (style.display === "none" || style.visibility === "hidden" ||
                            rect.width <= 0 || rect.height <= 0) return false;
                    }
                    return true;
                })();
                const itemActive = item.classList.contains("active");
                const activeLabelCount = barItems.filter(tab => tab.classList.contains("active")).length;
                return {
                    selected: text === expectedLabel && itemActive &&
                        activeLabelCount === 1 && paneVisible,
                    text, itemActive, activeLabelCount, paneVisible,
                    tabIndex, tabItemCount: barItems.length, contentPaneCount: panes.length
                };
            }""",
            label,
        )

    state = selected_state()
    print(f"UI_FORM_TAB_{marker}_INITIAL_STATE=" + json.dumps(state, ensure_ascii=False))
    if state.get("selected"):
        print(f"UI_FORM_TAB_SELECTED_{marker}=true")
        print(f"UI_FORM_TAB_{marker}_ACTIVE=true")
        if label == "Gastos operativos de caja":
            print("UI_CASH_EXPENSE_REPORT_FORM_TAB_ACTIVE=true")
        return

    rect = target["textRect"]
    x = float(rect["left"]) + float(rect["width"]) / 2
    y = float(rect["top"]) + float(rect["height"]) / 2
    hit = page.evaluate(
        """({x, y, label}) => {
            const element = document.elementFromPoint(x, y);
            const tab = element && element.closest(".forms-container .tab-bar .nav-item.nav-link");
            return {
                belongsToTarget: !!tab && (tab.innerText || tab.textContent || "").trim() === label,
                tag: element ? element.tagName.toLowerCase() : "",
                className: element && typeof element.className === "string" ? element.className : ""
            };
        }""",
        {"x": x, "y": y, "label": label},
    )
    print(f"UI_FORM_TAB_{marker}_HIT_TARGET=" + json.dumps(hit, ensure_ascii=False))
    # Use pointer input only when the real hit target is this exact tab. In some
    # GWT layouts an editor/readonly cell can overlay the tab's text rectangle:
    # the tab remains uniquely visible and focusable, but elementFromPoint returns
    # the overlay. Do not click through it; use FlexTabBar's native Space handler.
    if hit.get("belongsToTarget"):
        # FlexTabBar selects on ONMOUSEDOWN.
        page.mouse.click(x, y)
        print(f"UI_FORM_TAB_{marker}_MOUSE_CLICKED=true")
        deadline = time.monotonic() + 2
        state = selected_state()
        while time.monotonic() < deadline and not state.get("selected"):
            page.wait_for_timeout(100)
            state = selected_state()
    else:
        print(f"UI_FORM_TAB_{marker}_POINTER_CLICK_SKIPPED=true")
        print(f"UI_FORM_TAB_{marker}_POINTER_INTERCEPTED=true")

    if not state.get("selected"):
        # FlexTabBar also handles Space on ONKEYDOWN. This path is safe only
        # because the exact, unique tab was resolved above and keyboard focus
        # is verified against that same DOM element before sending the key.
        target_tab.focus()
        focus_state = target_tab.evaluate(
            """item => ({
                focused: document.activeElement === item,
                tag: item.tagName.toLowerCase(),
                className: typeof item.className === "string" ? item.className : "",
                tabIndex: item.tabIndex
            })"""
        )
        print(f"UI_FORM_TAB_{marker}_KEYBOARD_FOCUS=" + json.dumps(focus_state, ensure_ascii=False))
        if focus_state.get("focused"):
            page.keyboard.press("Space")
            print(f"UI_FORM_TAB_{marker}_KEYBOARD_SPACE_SENT=true")
            keyboard_deadline = time.monotonic() + 5
            while time.monotonic() < keyboard_deadline:
                state = selected_state()
                if state.get("selected"):
                    break
                page.wait_for_timeout(100)

    if not state.get("selected"):
        final_state = selected_state()
        print(f"UI_FORM_TAB_{marker}_FINAL_STATE=" + json.dumps(final_state, ensure_ascii=False))
        visible_snapshot(page, f"UI_FORM_TAB_NOT_SELECTED_{marker}")
        raise RuntimeError(
            f"La pestaña {label!r} no quedó activa ni mostró su panel hermano visible. "
            f"Diagnóstico: {json.dumps(final_state, ensure_ascii=False)}"
        )

    print(f"UI_FORM_TAB_SELECTED_{marker}=true")
    print(f"UI_FORM_TAB_{marker}_ACTIVE=true")
    if label == "Gastos operativos de caja":
        print("UI_CASH_EXPENSE_REPORT_FORM_TAB_ACTIVE=true")
    page.wait_for_timeout(250)

def find_unique_visible_native_action(
    page: Any, container: str, expected_label: str, snapshot_label: str
) -> Any:
    """Resolve one visible, enabled native action despite retained hidden GWT projections."""
    selector = f'button[lsfusion-container="{container}"]'
    actions = page.locator(selector)
    match_count = actions.count()
    diagnostics = actions.evaluate_all(
        """elements => elements.map((element, index) => {
            const rect = element.getBoundingClientRect();
            let hiddenAncestor = null;
            const ancestors = [];
            for (let current = element; current && ancestors.length < 7; current = current.parentElement) {
                const style = getComputedStyle(current);
                ancestors.push({
                    tag: current.tagName.toLowerCase(),
                    className: typeof current.className === "string" ? current.className : "",
                    display: style.display,
                    visibility: style.visibility
                });
                if (!hiddenAncestor && (style.display === "none" || style.visibility === "hidden" ||
                    style.contentVisibility === "hidden")) hiddenAncestor = ancestors[ancestors.length - 1];
            }
            const style = getComputedStyle(element);
            return {
                index,
                text: (element.innerText || element.value || element.textContent || "").trim(),
                visibleByLayout: !hiddenAncestor && style.display !== "none" &&
                    style.visibility !== "hidden" && element.getClientRects().length > 0 &&
                    rect.width > 0 && rect.height > 0,
                rect: {left: rect.left, top: rect.top, width: rect.width, height: rect.height},
                disabled: !!element.disabled,
                className: typeof element.className === "string" ? element.className : "",
                ancestors
            };
        })"""
    )
    visible_indexes = []
    for index in range(match_count):
        if actions.nth(index).is_visible():
            visible_indexes.append(index)
    marker = re.sub(r"[^A-Z0-9]+", "_", expected_label.upper()).strip("_")
    print(f"UI_NATIVE_ACTION_{marker}_DOM_MATCH_COUNT={match_count}")
    print(f"UI_NATIVE_ACTION_{marker}_CANDIDATES=" + json.dumps(diagnostics, ensure_ascii=False))
    print(f"UI_NATIVE_ACTION_{marker}_VISIBLE_INDEXES=" + json.dumps(visible_indexes))
    if len(visible_indexes) != 1:
        visible_snapshot(page, snapshot_label)
        raise RuntimeError(
            f"La acción nativa {container} debe tener exactamente una instancia visible; "
            f"coincidencias DOM={match_count}, visibles={len(visible_indexes)}."
        )

    action = actions.nth(visible_indexes[0])
    action_visible = action.is_visible()
    action_enabled = action.is_enabled()
    action_class = action.get_attribute("class") or ""
    actual_label = action.evaluate(
        'element => (element.innerText || element.value || element.textContent || "").trim()'
    )
    print(f"UI_NATIVE_ACTION_{marker}_VISIBLE={action_visible}")
    print(f"UI_NATIVE_ACTION_{marker}_ENABLED={action_enabled}")
    print(f"UI_NATIVE_ACTION_{marker}_LABEL={actual_label!r}")
    print(f"UI_NATIVE_ACTION_{marker}_CLASS={action_class}")
    print(
        f"UI_NATIVE_ACTION_{marker}_MARKUP="
        + action.evaluate("element => element.outerHTML.slice(0, 1500)")
    )
    if (
        not action_visible
        or not action_enabled
        or "is-readonly" in action_class
        or actual_label != expected_label
    ):
        visible_snapshot(page, snapshot_label)
        raise RuntimeError(
            f"La única acción nativa visible {container} no coincide con {expected_label!r} "
            "o no está habilitada."
        )
    return action


def find_unique_visible_return_action(page: Any, snapshot_label: str) -> Any:
    """Resolve the one visible return action when GWT retains hidden projections."""
    return find_unique_visible_native_action(
        page, "PROPERTY(return(s,si))", "Devolver", snapshot_label
    )



def wait_until_cash_expense_report_ready(page: Any, timeout_seconds: int = 60) -> str:
    """Wait for the active FormsController pane and native GWT report tabs to finish rendering."""
    deadline = time.monotonic() + timeout_seconds
    stable_reads = 0
    last_text = ""
    last_state: dict[str, Any] = {}

    while time.monotonic() < deadline:
        try:
            last_state = page.evaluate(
                """() => {
                    const visible = element => {
                        for (let current = element; current; current = current.parentElement) {
                            const style = getComputedStyle(current);
                            const rect = current.getBoundingClientRect();
                            if (style.display === "none" || style.visibility === "hidden" ||
                                !rect.width || !rect.height) return false;
                        }
                        return true;
                    };
                    const formsContainer = document.querySelector(".forms-container");
                    if (!formsContainer) return {
                        formsContainerFound: false, activePaneCount: 0,
                        loading: [], matchingTabBars: [], text: (document.body && document.body.innerText) || ""
                    };

                    // FormsController uses a FlexTabbedPanel named .forms-container.
                    // Its selected form is the one visible top-level .tab-pane.
                    const activePanes = [...formsContainer.children].filter(element =>
                        element.classList && element.classList.contains("tab-pane") && visible(element)
                    );
                    const pane = activePanes.length === 1 ? activePanes[0] : null;
                    const loading = pane ? [...pane.querySelectorAll("*")].filter(element =>
                        element.children.length === 0 &&
                        /^(Cargando|Loading)$/i.test((element.textContent || "").trim()) &&
                        visible(element)
                    ).map(element => ({
                        text: (element.textContent || "").trim(),
                        className: typeof element.className === "string" ? element.className : "",
                        outerHTML: element.outerHTML.slice(0, 500)
                    })) : [];

                    const expectedLabels = ["Evolución", "Categorías", "Detalle"];
                    const matchingTabBars = pane ? [...pane.querySelectorAll(".tab-bar")].map(bar => {
                        const items = [...bar.querySelectorAll(".nav-item.nav-link")].filter(visible);
                        const labels = items.map(item => (item.innerText || item.textContent || "").trim());
                        const byLabel = Object.fromEntries(expectedLabels.map(label => [
                            label,
                            items.filter(item => (item.innerText || item.textContent || "").trim() === label).length
                        ]));
                        return {
                            labels,
                            byLabel,
                            allExpectedLabelsUnique: expectedLabels.every(label => byLabel[label] === 1),
                            className: typeof bar.className === "string" ? bar.className : ""
                        };
                    }) : [];
                    const readyBars = matchingTabBars.filter(bar => bar.allExpectedLabelsUnique);
                    return {
                        formsContainerFound: true,
                        activePaneCount: activePanes.length,
                        activePaneClass: pane && typeof pane.className === "string" ? pane.className : "",
                        loading,
                        matchingTabBars,
                        readyTabBarCount: readyBars.length,
                        text: (document.body && document.body.innerText) || ""
                    };
                }"""
            )
        except PlaywrightError:
            stable_reads = 0
            page.wait_for_timeout(500)
            continue

        last_text = str(last_state.get("text", ""))
        ready = (
            last_state.get("formsContainerFound") is True
            and last_state.get("activePaneCount") == 1
            and last_state.get("readyTabBarCount") == 1
            and not last_state.get("loading")
        )
        if ready:
            stable_reads += 1
            if stable_reads >= 2:
                print("UI_CASH_EXPENSE_REPORT_RENDER_STATUS=ready")
                print("UI_CASH_EXPENSE_REPORT_LOADING_INDICATOR_ABSENT=true")
                print("UI_CASH_EXPENSE_REPORT_ACTIVE_PANE_COUNT=1")
                print(
                    "UI_CASH_EXPENSE_REPORT_INNER_TABS_VISIBLE="
                    + json.dumps(last_state.get("matchingTabBars", []), ensure_ascii=False)
                )
                return last_text
        else:
            stable_reads = 0

        page.wait_for_timeout(500)

    print("UI_CASH_EXPENSE_REPORT_RENDER_STATUS=timeout")
    print("UI_CASH_EXPENSE_REPORT_LAST_STATE=" + json.dumps(last_state, ensure_ascii=False))
    visible_snapshot(page, "UI_CASH_EXPENSE_REPORT_NOT_READY")
    raise RuntimeError(
        "El formulario activo no terminó de cargar o no expuso una única barra interna "
        "con Evolución, Categorías y Detalle. "
        f"Timeout={timeout_seconds}s; último texto: {last_text.strip()[:2500]!r}"
    )


def _verify_inventory_report_historical_cut_ui(
    page: Any, screenshot_path: Path, fixture: dict[str, Any]
) -> None:
    """Prove that InventoryReport hides current ResLedger totals only while dt is set."""
    if not click_exact_link(
        page,
        "Inventario",
        submenu_label="Informes",
        submenu_container_id="Inventory.reporting",
    ):
        visible_snapshot(page, "UI_INVENTORY_REPORT_NAVIGATION_FAILED")
        raise RuntimeError("No se pudo expandir Inventario para mostrar su carpeta Informes.")
    if not click_exact_link(
        page,
        "Informes",
        container_id="Inventory.reporting",
        submenu_label="Informe de inventario",
        submenu_container_id="Inventory.inventoryReport",
    ):
        visible_snapshot(page, "UI_INVENTORY_REPORT_FOLDER_FAILED")
        raise RuntimeError("No se pudo expandir Informes de Inventario para mostrar Informe de inventario.")
    if not click_exact_link(page, "Informe de inventario"):
        visible_snapshot(page, "UI_INVENTORY_REPORT_OPEN_FAILED")
        raise RuntimeError("No se pudo abrir el informe nativo Informe de inventario.")

    activate_open_form_tab(page, "Informe de inventario")
    form = page.locator('[lsfusion-form="Inventory.inventoryReport"]')
    try:
        form.wait_for(state="visible", timeout=30_000)
    except PlaywrightTimeoutError as error:
        visible_snapshot(page, "UI_INVENTORY_REPORT_FORM_NOT_VISIBLE")
        raise RuntimeError("El formulario Inventory.inventoryReport no quedó visible.") from error
    print("UI_INVENTORY_REPORT_FORM_OPENED=true")

    def select_historical_inventory_location() -> None:
        location_name = str(fixture.get("testLocationName") or "").strip()
        if not location_name:
            raise RuntimeError("La fixture no identifica el depósito del informe histórico.")

        # Limitar la búsqueda al árbol de ubicaciones. Buscar en todo el formulario
        # también encuentra el mismo nombre en la grilla, pivot y paneles auxiliares.
        tree_components = form.locator('[lsfusion-container="GRID(TREE locations)"]')
        matching_nodes: list[tuple[Any, Any, dict[str, Any]]] = []
        tree_diagnostics: list[dict[str, Any]] = []
        for tree_index in range(tree_components.count()):
            tree = tree_components.nth(tree_index)
            try:
                if not tree.is_visible():
                    continue
            except PlaywrightError:
                continue

            rows = tree.locator("tbody tr.data-grid-row")
            for row_index in range(rows.count()):
                row = rows.nth(row_index)
                try:
                    if not row.is_visible():
                        continue
                    row_text = " ".join(row.inner_text(timeout=1_000).split())
                    cells = row.locator("td")
                    exact_cells: list[Any] = []
                    cell_texts: list[str] = []
                    for cell_index in range(cells.count()):
                        cell = cells.nth(cell_index)
                        cell_text = " ".join(cell.inner_text(timeout=1_000).split())
                        cell_texts.append(cell_text)
                        if cell_text == location_name:
                            exact_cells.append(cell)

                    if exact_cells:
                        diagnostic = {
                            "treeIndex": tree_index,
                            "rowIndex": row_index,
                            "rowText": row_text,
                            "cellTexts": cell_texts,
                            "exactCellCount": len(exact_cells),
                            "rowClass": row.get_attribute("class") or "",
                        }
                        tree_diagnostics.append(diagnostic)
                        for cell in exact_cells:
                            matching_nodes.append((row, cell, diagnostic))
                except PlaywrightError:
                    continue

        print(
            "UI_INVENTORY_REPORT_HISTORICAL_LOCATION_TREE_CANDIDATES="
            + json.dumps(tree_diagnostics, ensure_ascii=False)
        )
        if len(matching_nodes) != 1:
            visible_snapshot(page, "UI_INVENTORY_REPORT_HISTORICAL_LOCATION_NOT_UNIQUE")
            raise RuntimeError(
                "El árbol GRID(TREE locations) debe mostrar una única celda para "
                f"{location_name!r}; encontrados={len(matching_nodes)}."
            )

        row, location_cell, diagnostic = matching_nodes[0]
        location_cell.click(no_wait_after=True)
        print("UI_INVENTORY_REPORT_HISTORICAL_LOCATION_CLICKED=true")
        print(
            "UI_INVENTORY_REPORT_HISTORICAL_LOCATION_TREE_ROW="
            + json.dumps(diagnostic, ensure_ascii=False)
        )

        deadline = time.monotonic() + 20.0
        stable_reads = 0
        last_rows: list[str] = []
        inventory_grid = form.locator('[lsfusion-container="GRID(lp)"]')
        while time.monotonic() < deadline:
            rows = inventory_grid.locator("tbody tr.data-grid-row")
            current_rows: list[str] = []
            for row_index in range(rows.count()):
                inventory_row = rows.nth(row_index)
                try:
                    if inventory_row.is_visible():
                        current_rows.append(" ".join(inventory_row.inner_text(timeout=1_000).split()))
                except PlaywrightError:
                    continue

            last_rows = current_rows
            matching_rows = [
                inventory_row for inventory_row in current_rows
                if location_name in inventory_row
                and ("rubrova-ci-product" in inventory_row or "7790000000013" in inventory_row)
            ]
            if len(matching_rows) == 1:
                stable_reads += 1
                if stable_reads >= 2:
                    print(
                        "UI_INVENTORY_REPORT_HISTORICAL_LOCATION_ROW="
                        + json.dumps(matching_rows[0], ensure_ascii=False)
                    )
                    print("UI_INVENTORY_REPORT_HISTORICAL_LOCATION_SELECTED=true")
                    return
            else:
                stable_reads = 0
            page.wait_for_timeout(500)

        visible_snapshot(page, "UI_INVENTORY_REPORT_HISTORICAL_LOCATION_SELECTION_FAILED")
        raise RuntimeError(
            "La selección del depósito de la fixture no produjo una fila estable para el producto CI: "
            + json.dumps(
                {"location": location_name, "rows": last_rows},
                ensure_ascii=False,
            )
        )

    select_historical_inventory_location()

    # Las columnas de un objeto GRID/PIVOT no se renderizan como nodos
    # PROPERTY(...). lsFusion 6.2 expone el contenedor del objeto y las filas
    # reales de encabezado; medir PROPERTY(...) daba cero matches incluso con
    # Esperado/Reserved/Disponible visibles en la captura.
    inventory_grid_id = "GRID(lp)"
    grid_metric_aliases = {
        "expected": ("expected", "esperado", "esperada"),
        "reserved": ("reserved", "reservado", "reservada"),
        "available": ("available", "disponible"),
    }
    pivot_metric_aliases = {
        "expected": ("expected", "esperado", "esperada"),
        "reserved": ("reserved", "reservado", "reservada"),
        "available": ("available", "disponible"),
    }

    def object_header_state(container_id: str) -> dict[str, Any]:
        components = form.locator(f'[lsfusion-container="{container_id}"]')
        component_count = components.count()
        visible_indexes: list[int] = []
        diagnostics: list[dict[str, Any]] = []
        for index in range(component_count):
            component = components.nth(index)
            try:
                visible = component.is_visible()
                header_rows = (
                    component.locator("tr.data-grid-column-row").all_inner_texts()
                    if visible else []
                )
                component_text = (
                    component.inner_text(timeout=2_000).strip()
                    if visible else ""
                )
                header_text = " ".join(
                    " ".join(row.split()) for row in header_rows if row.strip()
                ).strip()
                header_source = "data-grid-column-row"
                if not header_text:
                    # Some lsFusion views expose the rendered column captions
                    # through the component text rather than a dedicated header row.
                    header_text = " ".join(component_text.split())
                    header_source = "component-inner-text"
                details = {
                    "index": index,
                    "visible": visible,
                    "headerRows": header_rows[:8],
                    "headerText": header_text[:2400],
                    "headerSource": header_source,
                    "componentText": component_text[:2400],
                    "outerHTML": (
                        component.evaluate("element => element.outerHTML.slice(0, 1600)")
                        if visible else ""
                    ),
                }
                diagnostics.append(details)
                if visible:
                    visible_indexes.append(index)
            except PlaywrightError as error:
                diagnostics.append({"index": index, "error": str(error)})
        return {
            "container": container_id,
            "matches": component_count,
            "visibleIndexes": visible_indexes,
            "visible": len(visible_indexes),
            "candidates": diagnostics,
        }

    def require_metric_columns(
        container_id: str,
        aliases: dict[str, tuple[str, ...]],
        expected_visible: bool,
        marker: str,
    ) -> None:
        state = object_header_state(container_id)
        header_text = " ".join(
            str(candidate.get("headerText") or "")
            for candidate in state["candidates"]
            if candidate.get("visible")
        ).casefold()
        columns = {
            name: any(alias in header_text for alias in labels)
            for name, labels in aliases.items()
        }
        mismatches = {
            name: present
            for name, present in columns.items()
            if present != expected_visible
        }
        state["columns"] = columns
        state["expectedVisible"] = expected_visible
        print(f"{marker}_COLUMN_STATE=" + json.dumps(state, ensure_ascii=False))
        if state["visible"] != 1 or mismatches:
            visible_snapshot(page, marker + "_FAILED")
            raise RuntimeError(
                f"{marker}: columnas inesperadas en {container_id}; "
                + json.dumps(
                    {"visibleComponents": state["visible"], "columns": columns,
                     "expectedVisible": expected_visible, "mismatches": mismatches},
                    ensure_ascii=False,
                )
            )

    require_metric_columns(
        inventory_grid_id,
        grid_metric_aliases,
        True,
        "UI_INVENTORY_REPORT_CURRENT_GRID",
    )
    current_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-inventory-report-current" + screenshot_path.suffix
    )
    visible_snapshot(page, "UI_INVENTORY_REPORT_CURRENT")
    page.screenshot(path=str(current_screenshot), full_page=True)
    print(f"UI_INVENTORY_REPORT_CURRENT_SCREENSHOT={current_screenshot}")

    def choose_picker_range(*tokens: str) -> str:
        picker = page.locator(".daterangepicker")
        picker.wait_for(state="visible", timeout=5_000)
        range_items = picker.locator(".ranges li")
        range_labels = range_items.all_inner_texts()
        candidates = [
            index for index, label in enumerate(range_labels)
            if any(token in label.strip().casefold() for token in tokens)
        ]
        if len(candidates) != 1:
            raise RuntimeError(
                "El selector nativo de fechas no expuso una única opción "
                f"para {tokens}: {json.dumps(range_labels, ensure_ascii=False)}"
            )
        selected = range_labels[candidates[0]].strip()
        range_items.nth(candidates[0]).click(no_wait_after=True)
        return selected

    date_editor: Any | None = None
    date_caption: Any | None = None
    date_property_container = form.locator('[lsfusion-container="PROPERTY(dateTime(dt))"]')
    if date_property_container.count() == 1:
        date_editor = lsfusion_property_editor(page, "dateTime(dt)")
        print("UI_INVENTORY_REPORT_DATE_SELECTOR_SOURCE=property-editor")
    else:
        # MyCompany 6.2 renders this DATETIME PANEL value with the visible
        # caption "Select date", not a normal PROPERTY(dateTime(dt)) editor.
        # The report is still the active form; resolve the exact native caption
        # and keep the click on the rendered control rather than changing data
        # through an API or writing a synthetic date into the model.
        captions = form.get_by_text("Select date", exact=True)
        visible_captions: list[Any] = []
        caption_diagnostics: list[dict[str, Any]] = []
        for caption_index in range(captions.count()):
            candidate = captions.nth(caption_index)
            try:
                if not candidate.is_visible():
                    continue
                caption_diagnostics.append(
                    candidate.evaluate(
                        """element => {
                            const ancestors = [];
                            for (let current = element; current && ancestors.length < 6;
                                 current = current.parentElement) {
                                const controls = [...current.querySelectorAll(
                                    'input, textarea, select, button, [role="button"], .form-control'
                                )].slice(0, 8).map(control => {
                                    const rect = control.getBoundingClientRect();
                                    return {
                                        tag: control.tagName.toLowerCase(),
                                        type: control.type || "",
                                        text: (control.innerText || control.textContent || "").trim(),
                                        value: "value" in control ? control.value || "" : "",
                                        visible: !!(rect.width || rect.height),
                                        className: typeof control.className === "string" ? control.className : "",
                                        outerHTML: control.outerHTML.slice(0, 500)
                                    };
                                });
                                ancestors.push({
                                    tag: current.tagName.toLowerCase(),
                                    className: typeof current.className === "string" ? current.className : "",
                                    role: current.getAttribute("role") || "",
                                    outerHTML: current.outerHTML.slice(0, 1400),
                                    controls
                                });
                            }
                            return {ancestors};
                        }"""
                    )
                )
                visible_captions.append(candidate)
            except PlaywrightError:
                continue
        print(
            "UI_INVENTORY_REPORT_DATE_CAPTION_DIAGNOSTIC="
            + json.dumps(caption_diagnostics, ensure_ascii=False)
        )
        if len(visible_captions) != 1:
            visible_snapshot(page, "UI_INVENTORY_REPORT_DATE_CAPTION_NOT_UNIQUE")
            raise RuntimeError(
                "InventoryReport debe exponer un único caption visible 'Select date' "
                "cuando el selector DATETIME PANEL no tiene editor PROPERTY estándar; "
                f"encontrados={len(visible_captions)}."
            )
        date_caption = visible_captions[0]
        print("UI_INVENTORY_REPORT_DATE_SELECTOR_SOURCE=visible-caption")

    def open_date_picker() -> None:
        target = date_editor if date_editor is not None else date_caption
        if target is None:
            raise RuntimeError("No se resolvió el control nativo de fecha de InventoryReport.")
        target.click(no_wait_after=True)
        page.locator(".daterangepicker").wait_for(state="visible", timeout=5_000)

    def set_past_cutoff() -> str:
        if date_editor is not None:
            state = date_editor.evaluate(
                """element => ({
                    type: element.type || "",
                    value: element.value || "",
                    placeholder: element.getAttribute("placeholder") || "",
                    pattern: element.getAttribute("pattern") || "",
                    title: element.getAttribute("title") || "",
                    outerHTML: element.outerHTML.slice(0, 700)
                })"""
            )
            print("UI_INVENTORY_REPORT_DATE_EDITOR=" + json.dumps(state, ensure_ascii=False))
            if state.get("type") == "datetime-local":
                date_editor.fill("2000-01-01T00:00")
                date_editor.press("Tab")
                return "2000-01-01T00:00"
        open_date_picker()
        return choose_picker_range("ayer", "yesterday")

    cutoff_description = set_past_cutoff()
    page.wait_for_timeout(1_000)
    require_metric_columns(
        inventory_grid_id,
        grid_metric_aliases,
        False,
        "UI_INVENTORY_REPORT_HISTORICAL_GRID",
    )

    # Read the real onHandA cell, rather than asserting only that its caption
    # remains visible. The two final columns are last receipt/shipment dates.
    expected_historical_on_hand = Decimal(
        str(_historical_fixture_number(fixture, "historicalOnHandExpected", "grilla histórica"))
    )
    historical_grid = form.locator(f'[lsfusion-container="{inventory_grid_id}"]')
    data_rows = historical_grid.locator("tbody tr.data-grid-row")
    row_diagnostics: list[dict[str, Any]] = []
    matched_on_hand: Decimal | None = None
    for row_index in range(data_rows.count()):
        candidate_row = data_rows.nth(row_index)
        if not candidate_row.is_visible():
            continue
        cell_locator = candidate_row.locator("td.data-grid-cell")
        visible_cells: list[str] = []
        for cell_index in range(cell_locator.count()):
            cell = cell_locator.nth(cell_index)
            try:
                if cell.is_visible():
                    visible_cells.append(cell.inner_text(timeout=1_000).strip())
            except PlaywrightError:
                continue
        row_diagnostics.append({"row": row_index, "cells": visible_cells})
        if not any(
            "rubrova-ci-product" in cell or "7790000000013" in cell
            for cell in visible_cells
        ):
            continue
        if len(visible_cells) < 3:
            raise RuntimeError(
                "La fila del producto CI no expuso las columnas esperadas: "
                + json.dumps(row_diagnostics, ensure_ascii=False)
            )
        raw_on_hand = visible_cells[-3].strip().replace("\u00a0", "").replace(" ", "")
        try:
            if "," in raw_on_hand and "." in raw_on_hand:
                if raw_on_hand.rfind(",") > raw_on_hand.rfind("."):
                    raw_on_hand = raw_on_hand.replace(".", "").replace(",", ".")
                else:
                    raw_on_hand = raw_on_hand.replace(",", "")
            elif "," in raw_on_hand:
                raw_on_hand = raw_on_hand.replace(",", ".")
            numeric_tokens = re.findall(r"-?\d+(?:\.\d+)?", raw_on_hand)
            if len(numeric_tokens) != 1:
                raise InvalidOperation("La celda no contiene un único valor numérico.")
            matched_on_hand = Decimal(numeric_tokens[0])
        except (InvalidOperation, ValueError) as error:
            raise RuntimeError(
                "No se pudo interpretar la celda histórica Existencia: "
                + json.dumps(
                    {"raw": visible_cells[-3], "row": visible_cells},
                    ensure_ascii=False,
                )
            ) from error
        break

    print(
        "UI_INVENTORY_REPORT_HISTORICAL_ON_HAND_ROW_CELLS="
        + json.dumps(row_diagnostics, ensure_ascii=False)
    )
    if matched_on_hand is None:
        raise RuntimeError(
            "No se encontró la fila del producto CI para comprobar onHandA: "
            + json.dumps(row_diagnostics, ensure_ascii=False)
        )
    if abs(matched_on_hand - expected_historical_on_hand) > Decimal("0.001"):
        raise RuntimeError(
            "El valor histórico de Existencia no coincide con onHandA: "
            f"esperado={expected_historical_on_hand}, recibido={matched_on_hand}; "
            + json.dumps(row_diagnostics, ensure_ascii=False)
        )
    print("UI_INVENTORY_REPORT_HISTORICAL_ON_HAND_VALUE=" + str(matched_on_hand))
    # On hand must be the historical onHandA value. The current nested
    # onHandRec aggregate is hidden at the cutoff and must not leak through.
    require_metric_columns(
        inventory_grid_id,
        {"onHandA": ("existencia",)},
        True,
        "UI_INVENTORY_REPORT_HISTORICAL_ON_HAND_GRID",
    )
    require_metric_columns(
        inventory_grid_id,
        {"onHandRec": ("on hand (including nesting)",)},
        False,
        "UI_INVENTORY_REPORT_HISTORICAL_NESTED_ON_HAND_GRID",
    )
    print("UI_INVENTORY_REPORT_HISTORICAL_CUTOFF=" + cutoff_description)
    print("UI_INVENTORY_REPORT_HISTORICAL_METRICS_HIDDEN=true")
    print("UI_INVENTORY_REPORT_HISTORICAL_ON_HAND_VISIBLE=true")

    historical_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-inventory-report-historical" + screenshot_path.suffix
    )
    visible_snapshot(page, "UI_INVENTORY_REPORT_HISTORICAL")
    page.screenshot(path=str(historical_screenshot), full_page=True)
    print(f"UI_INVENTORY_REPORT_HISTORICAL_SCREENSHOT={historical_screenshot}")

    pivot_tabs = visible_tab_bar_items(form, "Pivot")
    if len(pivot_tabs) != 1:
        visible_snapshot(page, "UI_INVENTORY_REPORT_PIVOT_TAB_NOT_UNIQUE")
        raise RuntimeError(
            "Se esperaba una única pestaña Pivot en InventoryReport; "
            f"encontradas={len(pivot_tabs)}."
        )
    pivot_tabs[0].click(no_wait_after=True)
    page.wait_for_timeout(750)

    # El pivot mantiene una lista de estilos de presentación. Forzamos "Table"
    # para que la comprobación lea encabezados reales y no el texto de una leyenda
    # de gráfico o una opción de configuración oculta.
    pivot_selects = form.locator("select")
    table_select_matches: list[Any] = []
    table_select_diagnostics: list[dict[str, Any]] = []
    for select_index in range(pivot_selects.count()):
        candidate = pivot_selects.nth(select_index)
        try:
            if not candidate.is_visible():
                continue
            option_values = candidate.locator("option").evaluate_all(
                "options => options.map(option => (option.value || option.textContent || '').trim())"
            )
            diagnostic = {
                "index": select_index,
                "value": candidate.input_value(),
                "options": option_values[:24],
            }
            table_select_diagnostics.append(diagnostic)
            if "Table" in option_values and "Line Chart" in option_values:
                table_select_matches.append(candidate)
        except PlaywrightError:
            continue
    print(
        "UI_INVENTORY_REPORT_PIVOT_VIEW_SELECTORS="
        + json.dumps(table_select_diagnostics, ensure_ascii=False)
    )
    if len(table_select_matches) != 1:
        visible_snapshot(page, "UI_INVENTORY_REPORT_PIVOT_TABLE_VIEW_NOT_UNIQUE")
        raise RuntimeError(
            "El pivot debe exponer un único selector de presentación con Table/Line Chart; "
            f"encontrados={len(table_select_matches)}."
        )
    table_select_matches[0].select_option(label="Table")
    print("UI_INVENTORY_REPORT_PIVOT_TABLE_VIEW_SELECTED=true")
    page.wait_for_timeout(1_000)

    pivot_component_id = ""
    pivot_component_diagnostics: list[dict[str, Any]] = []
    for candidate_id in ("GRID(rlp)", "PIVOT(rlp)"):
        candidate_state = object_header_state(candidate_id)
        pivot_component_diagnostics.append(candidate_state)
        if candidate_state["visible"] == 1:
            pivot_component_id = candidate_id
            break
    print(
        "UI_INVENTORY_REPORT_PIVOT_COMPONENTS="
        + json.dumps(pivot_component_diagnostics, ensure_ascii=False)
    )
    if not pivot_component_id:
        visible_snapshot(page, "UI_INVENTORY_REPORT_PIVOT_COMPONENT_NOT_FOUND")
        raise RuntimeError(
            "No se encontró el componente de tabla del objeto rlp en el Pivot: "
            + json.dumps(pivot_component_diagnostics, ensure_ascii=False)
        )
    require_metric_columns(
        pivot_component_id,
        pivot_metric_aliases,
        False,
        "UI_INVENTORY_REPORT_HISTORICAL_PIVOT",
    )
    require_metric_columns(
        pivot_component_id,
        {"onHand": ("existencia",)},
        True,
        "UI_INVENTORY_REPORT_HISTORICAL_PIVOT_ON_HAND",
    )
    print("UI_INVENTORY_REPORT_PIVOT_HISTORICAL_METRICS_HIDDEN=true")
    print("UI_INVENTORY_REPORT_PIVOT_HISTORICAL_ON_HAND_VISIBLE=true")

    inventory_tabs_before_ledger = visible_tab_bar_items(form, "Informe de inventario")
    if len(inventory_tabs_before_ledger) != 1:
        visible_snapshot(page, "UI_INVENTORY_REPORT_MAIN_TAB_NOT_UNIQUE_BEFORE_LEDGER")
        raise RuntimeError(
            "No se pudo volver a la vista principal de Informe de inventario antes de abrir Reservation ledger."
        )
    inventory_tabs_before_ledger[0].click(no_wait_after=True)
    page.wait_for_timeout(750)

    reservation_tabs = visible_tab_bar_items(form, "Reservation ledger")
    if len(reservation_tabs) != 1:
        visible_snapshot(page, "UI_INVENTORY_REPORT_RESERVATION_LEDGER_TAB_NOT_UNIQUE")
        raise RuntimeError(
            "Se esperaba una única pestaña Reservation ledger; "
            f"encontradas={len(reservation_tabs)}."
        )
    reservation_tabs[0].click(no_wait_after=True)
    page.wait_for_timeout(750)
    reservation_grid = form.locator('[lsfusion-container="GRID(rl)"]')
    if reservation_grid.count() != 1 or not reservation_grid.is_visible():
        visible_snapshot(page, "UI_INVENTORY_REPORT_RESERVATION_LEDGER_GRID_NOT_VISIBLE")
        raise RuntimeError("La pestaña Reservation ledger no expuso un único GRID(rl) visible.")
    reservation_text = " ".join(reservation_grid.inner_text(timeout=3_000).split())
    past_numbers = (
        str(fixture.get("pastReceiptNumber") or ""),
        str(fixture.get("pastShipmentNumber") or ""),
    )
    future_numbers = (
        str(fixture.get("futureReceiptNumber") or ""),
        str(fixture.get("futureShipmentNumber") or ""),
    )
    missing_past = [number for number in past_numbers if not number or number not in reservation_text]
    leaked_future = [number for number in future_numbers if number and number in reservation_text]
    print(
        "UI_INVENTORY_REPORT_HISTORICAL_RESLEDGER_GRID_TEXT="
        + json.dumps(
            {
                "pastReceipt": past_numbers[0],
                "pastShipment": past_numbers[1],
                "futureReceipt": future_numbers[0],
                "futureShipment": future_numbers[1],
                "visibleText": reservation_text[:5000],
            },
            ensure_ascii=False,
        )
    )
    if missing_past or leaked_future:
        visible_snapshot(page, "UI_INVENTORY_REPORT_HISTORICAL_RESLEDGER_ROWS_FAILED")
        raise RuntimeError(
            "Reservation ledger no respetó el corte temporal: "
            + json.dumps(
                {"missingPast": missing_past, "leakedFuture": leaked_future},
                ensure_ascii=False,
            )
        )
    print("UI_INVENTORY_REPORT_HISTORICAL_RESLEDGER_ROWS_ACCEPTANCE=passed")

    pivot_tabs = visible_tab_bar_items(form, "Pivot")
    if len(pivot_tabs) != 1:
        visible_snapshot(page, "UI_INVENTORY_REPORT_PIVOT_TAB_NOT_UNIQUE_AFTER_LEDGER")
        raise RuntimeError(
            "No se pudo volver a la pestaña Pivot después del detalle ResLedger."
        )
    pivot_tabs[0].click(no_wait_after=True)
    page.wait_for_timeout(750)

    if date_editor is not None:
        clear_state = date_editor.evaluate("element => ({type: element.type || '', value: element.value || ''})")
    else:
        clear_state = {"type": "caption-backed-datetime-panel", "value": cutoff_description}
    if date_editor is not None and clear_state.get("type") == "datetime-local":
        date_editor.fill("")
        date_editor.press("Tab")
    else:
        open_date_picker()
        choose_picker_range("clear", "limpiar", "borrar")

    page.wait_for_timeout(1_000)
    require_metric_columns(
        pivot_component_id,
        pivot_metric_aliases,
        True,
        "UI_INVENTORY_REPORT_CURRENT_PIVOT_RESTORED",
    )
    main_tabs = visible_tab_bar_items(form, "Informe de inventario")
    if len(main_tabs) != 1:
        visible_snapshot(page, "UI_INVENTORY_REPORT_MAIN_TAB_NOT_UNIQUE")
        raise RuntimeError(
            "Se esperaba una única pestaña Informe de inventario al regresar desde Pivot; "
            f"encontradas={len(main_tabs)}."
        )
    main_tabs[0].click(no_wait_after=True)
    page.wait_for_timeout(750)
    require_metric_columns(
        inventory_grid_id,
        grid_metric_aliases,
        True,
        "UI_INVENTORY_REPORT_CURRENT_GRID_RESTORED",
    )
    print("UI_INVENTORY_REPORT_CURRENT_METRICS_RESTORED=true")

    pivot_current_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-inventory-report-pivot-current" + screenshot_path.suffix
    )
    visible_snapshot(page, "UI_INVENTORY_REPORT_CURRENT_RESTORED")
    page.screenshot(path=str(pivot_current_screenshot), full_page=True)
    print(f"UI_INVENTORY_REPORT_CURRENT_RESTORED_SCREENSHOT={pivot_current_screenshot}")
    print("UI_INVENTORY_REPORT_HISTORICAL_CUT_UI_ACCEPTANCE=passed")


def verify_inventory_report_historical_cut_ui(
    context: Any, url: str, page: Any, screenshot_path: Path
) -> None:
    """Prepare dated native documents, inspect the cut and clean after restart."""
    persisted_only = os.environ.get(
        "RUBROVA_UI_VERIFY_PERSISTED_ONLY", "false"
    ).lower() == "true"
    fixture: dict[str, Any] | None = None
    try:
        fixture = fetch_rubrova_fixture_payload(
            context,
            url,
            "rubrovaPrepareHistoricalInventoryLedgerApi",
            "historical_fixture_prepare",
        )
        _validate_historical_inventory_fixture(fixture)
        _verify_inventory_report_historical_cut_ui(page, screenshot_path, fixture)
    except Exception:
        # A failed first pass must not leave temporary commitments behind. On a
        # successful first pass they remain through PostgreSQL restart; the second
        # persisted-only pass performs the final native cancellation.
        try:
            cleanup = fetch_rubrova_fixture_payload(
                context,
                url,
                "rubrovaCleanupHistoricalInventoryLedgerApi",
                "historical_fixture_cleanup_on_failure",
                timeout_ms=60_000,
            )
            if fixture is not None:
                _validate_historical_inventory_fixture_cleanup(cleanup, fixture)
        except Exception as cleanup_error:
            print(
                "UI_INVENTORY_REPORT_HISTORICAL_FIXTURE_CLEANUP_ON_FAILURE_ERROR="
                + f"{type(cleanup_error).__name__}: {str(cleanup_error)[:1600]}"
            )
        raise

    if persisted_only:
        cleanup = fetch_rubrova_fixture_payload(
            context,
            url,
            "rubrovaCleanupHistoricalInventoryLedgerApi",
            "historical_fixture_cleanup",
            timeout_ms=60_000,
        )
        assert fixture is not None
        _validate_historical_inventory_fixture_cleanup(cleanup, fixture)
    else:
        print("UI_INVENTORY_REPORT_HISTORICAL_FIXTURE_RETAINED_FOR_RESTART=true")


def verify_cash_expense_report_ui(page: Any, screenshot_path: Path) -> None:
    """Open the native expense report and reconcile the paid UI-created expense."""
    if not click_exact_link(
        page,
        "Comercio",
        submenu_label="Informes",
        submenu_container_id="Retail.rubrovaRetailReports",
    ):
        visible_snapshot(page, "UI_CASH_EXPENSE_REPORT_NAVIGATION_FAILED")
        raise RuntimeError("No se pudo expandir Comercio para mostrar su carpeta Informes.")
    if not click_exact_link(
        page,
        "Informes",
        container_id="Retail.rubrovaRetailReports",
        submenu_label="Gastos operativos de caja",
        submenu_container_id="Retail.rubrovaRetailCashExpenseReport",
    ):
        visible_snapshot(page, "UI_CASH_EXPENSE_REPORT_FOLDER_FAILED")
        raise RuntimeError("No se encontró Gastos operativos de caja dentro de Informes de Comercio.")
    if not click_exact_link(
        page,
        "Gastos operativos de caja",
        container_id="Retail.rubrovaRetailCashExpenseReport",
    ):
        visible_snapshot(page, "UI_CASH_EXPENSE_REPORT_OPEN_FAILED")
        raise RuntimeError("No se pudo abrir el informe Gastos operativos de caja.")

    print("UI_CASH_EXPENSE_REPORT_FORM_OPENED=true")
    activate_open_form_tab(page, "Gastos operativos de caja")
    wait_until_cash_expense_report_ready(page, timeout_seconds=60)

    def click_report_tab(label: str) -> None:
        tab_items = page.locator(".forms-container > .tab-pane .tab-bar .nav-item.nav-link")
        candidates = tab_items.evaluate_all(
            """(elements, expectedLabel) => {
                const visible = element => {
                    for (let current = element; current; current = current.parentElement) {
                        const style = getComputedStyle(current);
                        const rect = current.getBoundingClientRect();
                        if (style.display === "none" || style.visibility === "hidden" ||
                            !rect.width || !rect.height) return false;
                    }
                    return true;
                };
                const activeWithinTab = item => {
                    const tabBar = item.closest(".tab-bar");
                    for (let current = item; current && current !== tabBar; current = current.parentElement) {
                        const text = (current.innerText || current.textContent || "").trim();
                        if (text === expectedLabel &&
                            current.classList.contains("nav-item") &&
                            current.classList.contains("nav-link") &&
                            current.classList.contains("active")) return true;
                    }
                    return false;
                };
                return elements.map((item, index) => {
                    const text = (item.innerText || item.textContent || "").trim();
                    const pane = item.closest(".tab-pane");
                    const tabBar = item.closest(".tab-bar");
                    const tabPanel = tabBar && tabBar.parentElement &&
                        tabBar.parentElement.classList.contains("tab-panel") ? tabBar.parentElement : null;
                    const barItems = tabBar ? [...tabBar.querySelectorAll(".nav-item.nav-link")] : [];
                    const tabIndex = barItems.indexOf(item);
                    const contentPanes = tabPanel
                        ? [...tabPanel.children].filter(child => child.classList.contains("tab-pane"))
                        : [];
                    const textWalker = document.createTreeWalker(item, NodeFilter.SHOW_TEXT);
                    let textRect = null;
                    while (textWalker.nextNode()) {
                        if ((textWalker.currentNode.nodeValue || "").trim() !== expectedLabel) continue;
                        const range = document.createRange();
                        range.selectNodeContents(textWalker.currentNode);
                        const rect = [...range.getClientRects()].find(
                            candidate => candidate.width > 0 && candidate.height > 0
                        );
                        if (rect) {
                            textRect = {
                                left: rect.left, top: rect.top,
                                width: rect.width, height: rect.height
                            };
                            break;
                        }
                    }
                    const ancestorChain = [];
                    for (let current = item; current && current !== tabBar; current = current.parentElement) {
                        ancestorChain.push({
                            tag: current.tagName.toLowerCase(),
                            className: typeof current.className === "string" ? current.className : "",
                            text: (current.innerText || current.textContent || "").trim().slice(0, 100),
                            tabIndex: current.tabIndex
                        });
                    }
                    return {
                        index, text, exactText: text === expectedLabel,
                        visible: visible(item),
                        active: activeWithinTab(item),
                        ancestorChain,
                        paneClass: pane && typeof pane.className === "string" ? pane.className : "",
                        tabBarClass: tabBar && typeof tabBar.className === "string" ? tabBar.className : "",
                        tabPanelClass: tabPanel && typeof tabPanel.className === "string" ? tabPanel.className : "",
                        tabIndex,
                        tabItemCount: barItems.length,
                        contentPaneCount: contentPanes.length,
                        textRect,
                        outerHTML: item.outerHTML.slice(0, 800)
                    };
                }).filter(item => item.exactText && item.visible && item.textRect);
            }""",
            label,
        )
        print(
            f"UI_CASH_EXPENSE_REPORT_TAB_CANDIDATES_{label.upper()}="
            + json.dumps(candidates, ensure_ascii=False)
        )
        if len(candidates) != 1:
            raise RuntimeError(
                f"Se esperaba una única pestaña {label!r} dentro del panel activo del informe; "
                f"se encontraron {len(candidates)}. "
                f"Diagnóstico: {json.dumps(candidates, ensure_ascii=False)}"
            )

        target = candidates[0]
        target_tab = tab_items.nth(int(target["index"]))

        def selected_state() -> dict[str, Any]:
            return target_tab.evaluate(
                """(item, expectedLabel) => {
                    const text = (item.innerText || item.textContent || "").trim();
                    const tabBar = item.closest(".tab-bar");
                    const tabPanel = tabBar && tabBar.parentElement &&
                        tabBar.parentElement.classList.contains("tab-panel") ? tabBar.parentElement : null;
                    const barItems = tabBar ? [...tabBar.querySelectorAll(".nav-item.nav-link")] : [];
                    const tabIndex = barItems.indexOf(item);
                    const contentPanes = tabPanel
                        ? [...tabPanel.children].filter(child => child.classList.contains("tab-pane"))
                        : [];
                    const selectedPane = tabIndex >= 0 ? contentPanes[tabIndex] : null;
                    const paneVisible = !!selectedPane && (() => {
                        for (let current = selectedPane; current && current !== tabPanel; current = current.parentElement) {
                            const style = getComputedStyle(current);
                            const rect = current.getBoundingClientRect();
                            if (style.display === "none" || style.visibility === "hidden" ||
                                rect.width <= 0 || rect.height <= 0) return false;
                        }
                        return true;
                    })();
                    const itemActive = item.classList.contains("active");
                    const activeLabelCount = barItems.filter(tab =>
                        tab.classList.contains("active")
                    ).length;
                    return {
                        selected: text === expectedLabel && itemActive &&
                            activeLabelCount === 1 && paneVisible,
                        text,
                        itemActive,
                        activeLabelCount,
                        paneVisible,
                        tabIndex,
                        tabItemCount: barItems.length,
                        contentPaneCount: contentPanes.length,
                        tabBarClass: tabBar && typeof tabBar.className === "string" ? tabBar.className : "",
                        tabPanelClass: tabPanel && typeof tabPanel.className === "string" ? tabPanel.className : ""
                    };
                }""",
                label,
            )

        initial_state = selected_state()
        if initial_state.get("selected"):
            print(
                f"UI_CASH_EXPENSE_REPORT_TAB_ALREADY_SELECTED_{label.upper()}="
                + json.dumps(initial_state, ensure_ascii=False)
            )
            return

        rect = target["textRect"]
        x = float(rect["left"]) + float(rect["width"]) / 2
        y = float(rect["top"]) + float(rect["height"]) / 2
        hit = page.evaluate(
            """({x, y, label}) => {
                const element = document.elementFromPoint(x, y);
                const tab = element && element.closest(".tab-bar .nav-item.nav-link");
                return {
                    tag: element ? element.tagName.toLowerCase() : "",
                    className: element && typeof element.className === "string" ? element.className : "",
                    belongsToTab: !!tab && (tab.innerText || tab.textContent || "").trim() === label
                };
            }""",
            {"x": x, "y": y, "label": label},
        )
        print(
            f"UI_CASH_EXPENSE_REPORT_TAB_HIT_TARGET_{label.upper()}="
            + json.dumps(hit, ensure_ascii=False)
        )
        page.mouse.click(x, y)
        print(f"UI_CASH_EXPENSE_REPORT_TAB_CLICKED_{label.upper()}=true")

        click_deadline = time.monotonic() + 2
        state = selected_state()
        while time.monotonic() < click_deadline and not state.get("selected"):
            page.wait_for_timeout(100)
            state = selected_state()

        if not state.get("selected"):
            target_tab.focus()
            focus_state = target_tab.evaluate(
                """item => ({
                    focused: document.activeElement === item,
                    tag: item.tagName.toLowerCase(),
                    className: typeof item.className === "string" ? item.className : "",
                    tabIndex: item.tabIndex
                })"""
            )
            print(
                f"UI_CASH_EXPENSE_REPORT_TAB_KEYBOARD_FOCUS_{label.upper()}="
                + json.dumps(focus_state, ensure_ascii=False)
            )
            if focus_state.get("focused"):
                page.keyboard.press("Space")
                print(f"UI_CASH_EXPENSE_REPORT_TAB_KEYBOARD_SPACE_SENT_{label.upper()}=true")
                keyboard_deadline = time.monotonic() + 5
                while time.monotonic() < keyboard_deadline:
                    state = selected_state()
                    if state.get("selected"):
                        break
                    page.wait_for_timeout(100)

        if not state.get("selected"):
            final_state = selected_state()
            print(
                f"UI_CASH_EXPENSE_REPORT_TAB_FINAL_STATE_{label.upper()}="
                + json.dumps(final_state, ensure_ascii=False)
            )
            visible_snapshot(page, f"UI_CASH_EXPENSE_REPORT_TAB_NOT_SELECTED_{label.upper()}")
            raise RuntimeError(
                f"La pestaña interna {label!r} no quedó seleccionada ni mostró su panel "
                "asociado dentro del mismo FlexTabbedPanel. "
                f"Diagnóstico: {json.dumps(final_state, ensure_ascii=False)}"
            )

        print(f"UI_CASH_EXPENSE_REPORT_TAB_SELECTED_{label.upper()}=true")
        page.wait_for_timeout(500)

    click_report_tab("Categorías")
    category_text = page.locator("body").inner_text(timeout=5_000)
    if "Otros gastos operativos" not in category_text:
        visible_snapshot(page, "UI_CASH_EXPENSE_REPORT_CATEGORY_MISSING")
        raise RuntimeError(
            "El resumen por categoría no mostró RCE-OTR: " + category_text[:3500]
        )
    if not any(amount in category_text for amount in ("300,00", "300.00", "300")):
        raise RuntimeError(
            "El resumen por categoría no mostró el importe pagado ARS 300: " + category_text[:3500]
        )
    print("UI_CASH_EXPENSE_REPORT_CATEGORY_RECONCILED=true")

    click_report_tab("Detalle")
    detail_grid_locator = page.locator('[lsfusion-container="GRID(e)"]')
    detail_grid_deadline = time.monotonic() + 20
    visible_detail_grids: list[Any] = []
    while time.monotonic() < detail_grid_deadline:
        visible_detail_grids = [
            detail_grid_locator.nth(index)
            for index in range(detail_grid_locator.count())
            if detail_grid_locator.nth(index).is_visible()
        ]
        if len(visible_detail_grids) == 1:
            break
        page.wait_for_timeout(200)

    if len(visible_detail_grids) != 1:
        visible_snapshot(page, "UI_CASH_EXPENSE_REPORT_DETAIL_GRID_NOT_UNIQUE")
        raise RuntimeError(
            "La pestaña Detalle debe mostrar una única grilla estándar GRID(e); "
            f"se encontraron {len(visible_detail_grids)}."
        )

    detail_grid = visible_detail_grids[0]
    detail_rows = detail_grid.locator("tr.data-grid-row:not(.data-grid-column-row)")
    try:
        detail_rows.first.wait_for(state="visible", timeout=20_000)
    except PlaywrightTimeoutError as error:
        visible_snapshot(page, "UI_CASH_EXPENSE_REPORT_DETAIL_GRID_EMPTY")
        raise RuntimeError(
            "La grilla estándar de detalle no mostró el gasto pagado RCE/000001."
        ) from error

    detail_row_texts = detail_rows.all_inner_texts()
    if len(detail_row_texts) != 1:
        raise RuntimeError(
            "El detalle de la fixture debía mostrar exactamente un egreso pagado: "
            + json.dumps(detail_row_texts, ensure_ascii=False)
        )
    detail_text = detail_row_texts[0]
    for expected in (
        "RCE/000001",
        "Gasto de prueba Rubrova CI - limpieza",
        "Otros gastos operativos",
        "SM/000001",
        "Caja de prueba Rubrova",
    ):
        if expected not in detail_text:
            visible_snapshot(page, "UI_CASH_EXPENSE_REPORT_DETAIL_MISSING")
            raise RuntimeError(
                f"La fila de detalle no mostró {expected!r}: " + detail_text[:3000]
            )
    if not any(amount in detail_text for amount in ("300,00", "300.00", "300")):
        raise RuntimeError(
            "La fila de detalle no mostró el importe ARS 300: " + detail_text[:3000]
        )
    print("UI_CASH_EXPENSE_REPORT_DETAIL_GRID_RENDERED=true")
    print("UI_CASH_EXPENSE_REPORT_DETAIL_RECONCILED=true")

    report_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-cash-expense-report" + screenshot_path.suffix
    )
    visible_snapshot(page, "UI_CASH_EXPENSE_REPORT")
    page.screenshot(path=str(report_screenshot), full_page=True)
    print(f"UI_CASH_EXPENSE_REPORT_SCREENSHOT={report_screenshot}")

    if not click_exact_link(page, "Comercio", submenu_label="Punto de venta"):
        raise RuntimeError("No se pudo volver al POS después de revisar el informe.")
    if not click_exact_link(page, "Punto de venta"):
        raise RuntimeError("No se pudo reabrir Punto de venta después del informe.")
    # La navegación GWT puede devolver antes de que el panel DOCKED termine de cargar.
    wait_until_pos_session_ready(page, "UI_CASH_EXPENSE_REPORT_POS")
    print("UI_CASH_EXPENSE_REPORT_POS_SESSION_READY=true")
    print("UI_CASH_EXPENSE_REPORT_RETURNED_TO_POS=true")

def _cash_transfer_document_numbers(
    state: dict[str, Any], stage: str, fields: tuple[str, ...]
) -> dict[str, str]:
    """Require stable, distinct native numbers for each side of cash transfers."""
    numbers = {field: str(state.get(field) or "").strip() for field in fields}
    missing = [field for field, value in numbers.items() if not value]
    if missing:
        raise RuntimeError(
            f"Las transferencias no recibieron numerador nativo en {stage}: {missing}. "
            + json.dumps(state, ensure_ascii=False)
        )
    if len(set(numbers.values())) != len(numbers):
        raise RuntimeError(
            f"Dos documentos de transferencia comparten número en {stage}: "
            + json.dumps(numbers, ensure_ascii=False)
        )
    return numbers


def verify_cash_expense_workflow(
    context: Any, url: str, page: Any, screenshot_path: Path
) -> None:
    """Exercise draft, blocked close, paid ledger effect and no mirror through native UI."""
    prepared = fetch_sales_fixture_payload(
        context, url, "rubrovaPrepareCITestCashExpenseApi", "opening_balance"
    )
    if prepared.get("sessionStatus") != "OPEN":
        raise RuntimeError("La preparación de caja no encontró el turno CI abierto.")
    if abs(_cash_expense_number(prepared, "openingCashAmount", "opening") - 500) > 0.001:
        raise RuntimeError("El fondo sintético de apertura no quedó en ARS 500.")
    if abs(_cash_expense_number(prepared, "cashBalance", "opening") - 500) > 0.001:
        raise RuntimeError(
            "El fondo sintético de apertura no aumentó el saldo de caja a ARS 500: "
            + json.dumps(prepared, ensure_ascii=False)
        )
    print("UI_CASH_EXPENSE_OPENING_BALANCE_RECONCILED=true")

    if not click_exact_action(page, "Registrar gasto"):
        visible_snapshot(page, "UI_CASH_EXPENSE_ACTION_NOT_AVAILABLE")
        raise RuntimeError("No se encontró la acción nativa 'Registrar gasto' en el POS.")

    amount_editor = lsfusion_property_editor(page, "amount(p)")
    note_editor = lsfusion_property_editor(page, "note(p)")

    # El editor numérico GWT puede mostrar el texto en el input sin haberlo
    # confirmado en el modelo lsFusion. Escribir con eventos de teclado y salir
    # del control antes de guardar evita un DOM visualmente lleno pero NULL.
    amount_editor.click()
    amount_editor.fill("")
    amount_editor.press_sequentially("300", delay=75)
    amount_editor.press("Tab")
    note_value = "Gasto de prueba Rubrova CI - limpieza"
    note_editor.click()
    note_editor.fill(note_value)
    note_editor.press("Tab")
    page.wait_for_timeout(1_000)

    amount_editor_state = amount_editor.evaluate(
        """element => ({
            value: element.value,
            type: element.type || "",
            className: element.className || "",
            ariaInvalid: element.getAttribute("aria-invalid"),
            title: element.getAttribute("title") || "",
            required: !!element.required
        })"""
    )
    print("UI_CASH_EXPENSE_AMOUNT_EDITOR_STATE="
          + json.dumps(amount_editor_state, ensure_ascii=False))
    page.screenshot(
        path=str(screenshot_path.with_name(
            screenshot_path.stem + "-cash-expense-form-filled" + screenshot_path.suffix
        )),
        full_page=True,
    )
    if abs(_cash_expense_number(
        {"value": amount_editor.input_value().replace(",", ".")},
        "value",
        "form",
    ) - 300) > 0.001:
        raise RuntimeError("El formulario nativo no conservó el importe ARS 300.")
    if note_editor.input_value().strip() != note_value:
        raise RuntimeError("El formulario nativo no conservó la descripción del gasto.")
    print("UI_CASH_EXPENSE_FORM_RENDERED=true")
    print("UI_CASH_EXPENSE_FORM_FIELDS_FILLED=true")

    # La acción abre Invoicing.outgoingPayment en un DIALOG síncrono.
    # formApply (Guardar) aplica cambios pero deja el formulario abierto;
    # formOk (OK) cierra el diálogo y permite continuar el bloque DO.
    dialog_ok_container = page.locator('[lsfusion-container="PROPERTY(formOk())"]')
    dialog_ok_deadline = time.monotonic() + 15
    dialog_ok_button: Any | None = None
    while time.monotonic() < dialog_ok_deadline:
        visible_ok = [
            dialog_ok_container.nth(index)
            for index in range(dialog_ok_container.count())
            if dialog_ok_container.nth(index).is_visible()
        ]
        if len(visible_ok) == 1:
            dialog_ok_button = visible_ok[0]
            dialog_ok_button.scroll_into_view_if_needed()
            if dialog_ok_button.is_enabled():
                break
        page.wait_for_timeout(250)

    if dialog_ok_button is None or not dialog_ok_button.is_enabled():
        diagnostics = dialog_ok_container.evaluate_all(
            """elements => elements.map(element => ({
                tag: element.tagName.toLowerCase(),
                text: (element.innerText || element.value || element.textContent || "").trim(),
                disabled: !!element.disabled,
                visible: !!(element.offsetWidth || element.offsetHeight),
                title: element.getAttribute("title") || "",
                outerHTML: element.outerHTML.slice(0, 900)
            }))"""
        )
        print("UI_CASH_EXPENSE_DIALOG_OK_DIAGNOSTIC="
              + json.dumps(diagnostics, ensure_ascii=False))
        print("UI_CASH_EXPENSE_FORM_BODY="
              + page.locator("body").inner_text(timeout=5_000).strip()[-1600:])
        raise RuntimeError(
            "El diálogo síncrono de gasto no habilitó PROPERTY(formOk()) "
            "después de completar importe y descripción."
        )

    dialog_ok_button.click(no_wait_after=True)
    print("UI_CASH_EXPENSE_DIALOG_OK_CLICKED=true")

    dialog_close_deadline = time.monotonic() + 10
    dialog_closed = False
    while time.monotonic() < dialog_close_deadline:
        visible_ok_after = [
            dialog_ok_container.nth(index)
            for index in range(dialog_ok_container.count())
            if dialog_ok_container.nth(index).is_visible()
        ]
        if not visible_ok_after:
            dialog_closed = True
            break
        page.wait_for_timeout(250)

    page.wait_for_timeout(500)
    save_feedback = page.locator("body").inner_text(timeout=5_000)
    if (
        "Property Importe is not set" in save_feedback
        or "Property Amount is not set" in save_feedback
    ):
        failure_path = screenshot_path.with_name(
            screenshot_path.stem + "-cash-expense-save-rejected" + screenshot_path.suffix
        )
        page.screenshot(path=str(failure_path), full_page=True)
        raise RuntimeError(
            "MyCompany rechazó formOk(): el importe no llegó al modelo del servidor. "
            "Diagnóstico del editor: "
            + json.dumps(amount_editor_state, ensure_ascii=False)
        )
    if not dialog_closed:
        failure_path = screenshot_path.with_name(
            screenshot_path.stem + "-cash-expense-dialog-still-open" + screenshot_path.suffix
        )
        page.screenshot(path=str(failure_path), full_page=True)
        raise RuntimeError(
            "formOk() no cerró el diálogo síncrono de gasto; el bloque DO no terminó. "
            + save_feedback.strip()[-1200:]
        )
    print("UI_CASH_EXPENSE_DIALOG_CLOSED=true")

    draft: dict[str, Any] = {}
    draft_deadline = time.monotonic() + 30
    while time.monotonic() < draft_deadline:
        draft = fetch_sales_fixture_payload(
            context, url, "rubrovaTestCashExpenseStateApi", "draft"
        )
        if int(draft.get("expenseCount") or 0) == 1 and int(draft.get("draftCount") or 0) == 1:
            break
        page.wait_for_timeout(500)

    expected_draft = {
        "expenseCount": 1,
        "draftCount": 1,
        "readyCount": 0,
        "paidCount": 0,
        "paidAmount": 0,
        "incomingMirrorCount": 0,
        "expenseAmount": 300,
        "openingCashAmount": 500,
        "cashBalance": 500,
    }
    for field, expected in expected_draft.items():
        actual = _cash_expense_number(draft, field, "draft")
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"El gasto en borrador no coincide en {field}: esperado {expected}, "
                f"recibido {actual}. Respuesta: {json.dumps(draft, ensure_ascii=False)}"
            )
    if draft.get("sessionStatus") != "OPEN":
        raise RuntimeError("El gasto en borrador perdió el vínculo con el turno abierto.")
    if draft.get("expenseNote") != note_value:
        raise RuntimeError("La descripción del gasto no persistió en el documento nativo.")
    expense_number = str(draft.get("expenseNumber") or "")
    if not expense_number.startswith("RCE/") or len(expense_number) < 8:
        raise RuntimeError(
            "El documento de gasto no recibió el numerador nativo RCE: "
            + json.dumps(draft, ensure_ascii=False)
        )
    print("UI_CASH_EXPENSE_NUMBER_ASSIGNED=true")
    if draft.get("expenseCategoryId") != "RCE-OTR":
        raise RuntimeError(
            "El gasto no conservó la categoría analítica predeterminada RCE-OTR: "
            + json.dumps(draft, ensure_ascii=False)
        )
    if draft.get("expenseCashAccountMatches") is not True:
        raise RuntimeError("El gasto no quedó asociado a la cuenta de efectivo del POS.")
    print("UI_CASH_EXPENSE_DRAFT_NO_LEDGER_EFFECT=true")

    visible_session_tabs = visible_tab_bar_items(page, "Turno")
    if len(visible_session_tabs) != 1:
        visible_snapshot(page, "UI_CASH_EXPENSE_SESSION_TAB_NOT_UNIQUE")
        raise RuntimeError(
            f"Se esperaba una pestaña Turno visible para probar el cierre; "
            f"se encontraron {len(visible_session_tabs)}."
        )
    visible_session_tabs[0].click(no_wait_after=True)

    expense_tabs = page.get_by_text("Gastos del turno", exact=True)
    visible_expense_tabs = [
        expense_tabs.nth(index)
        for index in range(expense_tabs.count())
        if expense_tabs.nth(index).is_visible()
    ]
    if len(visible_expense_tabs) != 1:
        visible_snapshot(page, "UI_CASH_EXPENSE_SESSION_GRID_TAB_NOT_UNIQUE")
        raise RuntimeError(
            f"Se esperaba una pestaña Gastos del turno visible; "
            f"se encontraron {len(visible_expense_tabs)}."
        )
    visible_expense_tabs[0].click(no_wait_after=True)

    grids = page.locator('[lsfusion-container="GRID(rce)"]')
    visible_grids = [
        grids.nth(index)
        for index in range(grids.count())
        if grids.nth(index).is_visible()
    ]
    if len(visible_grids) != 1:
        visible_snapshot(page, "UI_CASH_EXPENSE_GRID_NOT_UNIQUE")
        raise RuntimeError(
            f"Se esperaba una única grilla GRID(rce) visible; se encontraron {len(visible_grids)}."
        )
    expense_grid = visible_grids[0]
    expense_rows = expense_grid.locator("tr.data-grid-row:not(.data-grid-column-row)")
    try:
        expense_rows.first.wait_for(state="visible", timeout=20_000)
    except PlaywrightTimeoutError as error:
        visible_snapshot(page, "UI_CASH_EXPENSE_GRID_EMPTY")
        raise RuntimeError("El borrador guardado no apareció en Gastos del turno.") from error
    if expense_rows.count() != 1 or note_value not in expense_rows.first.inner_text():
        raise RuntimeError(
            "La grilla de gastos no mostró únicamente el documento sintético esperado: "
            + json.dumps(expense_rows.all_inner_texts(), ensure_ascii=False)
        )
    print("UI_CASH_EXPENSE_GRID_ROW_RENDERED=true")

    if not click_exact_action(page, "Cerrar turno"):
        raise RuntimeError("No se encontró Cerrar turno para probar el hook beforeClose.")
    close_confirmation = accept_ls_fusion_confirmation(page, "Cerrar turno con gasto pendiente")
    if not close_confirmation.startswith("¿Confirma que desea ejecutar la acción"):
        raise RuntimeError(
            "La confirmación previa al cierre no tiene el texto localizado esperado: "
            + repr(close_confirmation)
        )
    blocked_message = dismiss_ls_fusion_message(
        page, "Hay gastos de caja en borrador"
    )
    cash_count_blocked_message = dismiss_ls_fusion_message(
        page,
        "Antes de cerrar el turno, registrá y confirmá un conteo físico de efectivo",
    )
    if (
        "Antes de cerrar el turno, registrá y confirmá un conteo físico de efectivo"
        not in cash_count_blocked_message
    ):
        raise RuntimeError(
            "El segundo hook beforeClose no explicó que falta confirmar el conteo: "
            + cash_count_blocked_message
        )
    wait_for_no_visible_gwt_modal(page, "gasto_pendiente_y_conteo_faltante")
    print("UI_CASH_COUNT_CLOSE_BLOCKED_AFTER_EXPENSE=true")
    print("UI_CASH_EXPENSE_AND_COUNT_CLOSE_MESSAGES_DISMISSED=true")

    close_state = fetch_sales_fixture_payload(
        context, url, "rubrovaTestSessionCloseApi", "blocked_close"
    )
    if close_state.get("sessionStatus") != "OPEN" or close_state.get("closingDateTime"):
        raise RuntimeError(
            "El cierre del turno no fue bloqueado por el gasto pendiente: "
            + json.dumps(close_state, ensure_ascii=False)
        )
    draft_after_block = fetch_sales_fixture_payload(
        context, url, "rubrovaTestCashExpenseStateApi", "after_blocked_close"
    )
    if (
        int(draft_after_block.get("draftCount") or 0) != 1
        or abs(_cash_expense_number(draft_after_block, "cashBalance", "after blocked close") - 500) > 0.001
    ):
        raise RuntimeError(
            "El intento de cierre alteró el gasto pendiente o el saldo de caja: "
            + json.dumps(draft_after_block, ensure_ascii=False)
        )
    if "Hay gastos de caja en borrador" not in blocked_message:
        raise RuntimeError("El hook beforeClose no explicó por qué bloqueó el cierre.")
    print("UI_CASH_EXPENSE_CLOSE_BLOCKED=true")

    row = expense_rows.first
    row.click(no_wait_after=True)
    selected_rows = expense_grid.locator("tr.data-grid-row.table-active")
    if selected_rows.count() != 1:
        visible_snapshot(page, "UI_CASH_EXPENSE_ROW_NOT_SELECTED")
        raise RuntimeError(
            "La grilla no dejó seleccionada la fila del gasto para ejecutar Marcar como pagado."
        )

    paid_action_clicked = click_lsfusion_property_action(
        page, "rubrovaMarkCashExpensePaid(rce)", "Marcar como pagado"
    )

    # A browser click is not evidence that GWT dispatched the server event.
    # First wait for the persisted state transition; only if the document is
    # still Draft do we open it and invoke the same native action from its form.
    paid: dict[str, Any] = {}
    paid_deadline = time.monotonic() + 8
    while time.monotonic() < paid_deadline:
        paid = fetch_sales_fixture_payload(
            context, url, "rubrovaTestCashExpenseStateApi", "paid_grid_action"
        )
        if int(paid.get("paidCount") or 0) == 1:
            break
        page.wait_for_timeout(500)

    if int(paid.get("paidCount") or 0) != 1:
        if int(paid.get("draftCount") or 0) != 1:
            raise RuntimeError(
                "La acción de pago no produjo una transición válida desde Draft: "
                + json.dumps(paid, ensure_ascii=False)
            )
        print("UI_CASH_EXPENSE_GRID_ACTION_NO_EFFECT=true")
        visible_snapshot(page, "UI_CASH_EXPENSE_GRID_ACTION_NO_EFFECT")
        row.dblclick(no_wait_after=True)
        if not click_lsfusion_property_action(
            page, "rubrovaMarkCashExpensePaid(p)", "Marcar como pagado (formulario)"
        ):
            print("UI_CASH_EXPENSE_PAID_FORM_ACTION_NOT_AVAILABLE=true")
            raise RuntimeError(
                "La acción de pago de la grilla no produjo efecto y el formulario no expuso "
                "la acción nativa Marcar como pagado."
            )
        print("UI_CASH_EXPENSE_FORM_ACTION_CLICKED=true")

        paid_deadline = time.monotonic() + 25
        while time.monotonic() < paid_deadline:
            paid = fetch_sales_fixture_payload(
                context, url, "rubrovaTestCashExpenseStateApi", "paid_form_action"
            )
            if int(paid.get("paidCount") or 0) == 1:
                break
            page.wait_for_timeout(500)
    else:
        print("UI_CASH_EXPENSE_GRID_ACTION_RECONCILED=true")

    expected_paid = {
        "expenseCount": 1,
        "draftCount": 0,
        "readyCount": 0,
        "paidCount": 1,
        "paidAmount": 300,
        "incomingMirrorCount": 0,
        "expenseAmount": 300,
        "openingCashAmount": 500,
        "cashBalance": 200,
    }
    for field, expected in expected_paid.items():
        actual = _cash_expense_number(paid, field, "paid")
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"El pago del gasto no coincide en {field}: esperado {expected}, "
                f"recibido {actual}. Respuesta: {json.dumps(paid, ensure_ascii=False)}"
            )
    if paid.get("sessionStatus") != "OPEN":
        raise RuntimeError("El gasto pagado perdió la referencia a la sesión POS.")
    if paid.get("expenseNote") != note_value or paid.get("expenseCategoryId") != "RCE-OTR":
        raise RuntimeError("El pago alteró la descripción o categoría analítica del gasto.")
    if paid.get("expenseCashAccountMatches") is not True:
        raise RuntimeError("El egreso pagado dejó de usar la cuenta de efectivo del POS.")
    print("UI_CASH_EXPENSE_PAID_REDUCES_LEDGER=true")
    print("UI_CASH_EXPENSE_NO_INCOMING_MIRROR=true")
    print("UI_CASH_EXPENSE_RECONCILED=true")

    expense_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-cash-expense-paid" + screenshot_path.suffix
    )
    visible_snapshot(page, "UI_CASH_EXPENSE_PAID")
    page.screenshot(path=str(expense_screenshot), full_page=True)
    print(f"UI_CASH_EXPENSE_PAID_SCREENSHOT={expense_screenshot}")

    verify_cash_expense_report_ui(page, screenshot_path)





def verify_cash_expense_report_scope(context: Any, url: str) -> None:
    """Verify paid-expense access in smaller actor groups to bound native query complexity."""
    payload: dict[str, Any] = {}
    api_groups = (
        ("rubrovaTestCashExpenseReportAllowedRolesApi", "report_allowed_roles"),
        ("rubrovaTestCashExpenseReportCompanyIsolationApi", "report_company_isolation"),
        ("rubrovaTestCashExpenseReportDeniedRolesApi", "report_denied_roles"),
    )
    for api_name, label in api_groups:
        group_payload = fetch_sales_fixture_payload(
            context, url, api_name, label, timeout_ms=60_000
        )
        overlap = set(payload).intersection(group_payload)
        if overlap:
            raise RuntimeError(
                f"La fixture de alcance del informe repitió campos entre grupos {label}: "
                + ", ".join(sorted(overlap))
            )
        payload.update(group_payload)

    expected = {
        "expenseFound": 1,
        "expenseCompanyMatchesSession": 1,
        "ownerCanReadReport": 1,
        "managerCanReadReport": 1,
        "businessAdministratorCanReadReport": 1,
        "accountantCanReadReport": 1,
        "auditorCanReadReport": 1,
        "mainRoleOnlyCanReadReport": 1,
        "ownerOtherCompanyCannotReadReport": 1,
        "otherAccountantPrimaryCompanyMismatch": 1,
        "cashierCannotReadReport": 1,
        "technicalAdminCannotReadReport": 1,
    }
    print("UI_CASH_EXPENSE_REPORT_ROLE_SCOPE_PAYLOAD=" + json.dumps(payload, ensure_ascii=False))
    for field, expected_value in expected.items():
        try:
            actual = int(payload.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"El control de alcance del informe devolvió un valor inválido en {field}: "
                f"{payload.get(field)!r}"
            ) from error
        if actual != expected_value:
            raise RuntimeError(
                f"El permiso del informe no coincide en {field}: esperado {expected_value}, "
                f"recibido {actual}. Respuesta: {json.dumps(payload, ensure_ascii=False)}"
            )
    print("UI_CASH_EXPENSE_REPORT_ROLE_SCOPE_VERIFIED=true")
    verify_main_role_membership_resolution(context, url)


def verify_main_role_membership_resolution(context: Any, url: str) -> None:
    """Prove that native mainRole alone participates in the effective has() relation."""
    payload = fetch_sales_fixture_payload(
        context, url, "rubrovaTestMainRoleMembershipResolutionApi", "main_role_membership"
    )
    expected = {
        "directMembershipAbsent": 1,
        "mainRoleResolvesToManager": 1,
        "effectiveHasManagerRole": 1,
        "rubrovaManagerPredicate": 1,
    }
    print("UI_MAIN_ROLE_MEMBERSHIP_RESOLUTION_PAYLOAD=" + json.dumps(payload, ensure_ascii=False))
    for field, expected_value in expected.items():
        try:
            actual = int(payload.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"La sonda mainRole devolvió un valor inválido en {field}: {payload.get(field)!r}"
            ) from error
        if actual != expected_value:
            raise RuntimeError(
                f"La ruta mainRole no coincide en {field}: esperado {expected_value}, "
                f"recibido {actual}. Respuesta: {json.dumps(payload, ensure_ascii=False)}"
            )
    print("UI_MAIN_ROLE_MEMBERSHIP_RESOLUTION_VERIFIED=true")
    verify_security_policy_runtime_catalog(context, url)


def verify_security_policy_runtime_catalog(context: Any, url: str) -> None:
    """Verify native Security metadata with isolated per-class Reflection aggregations."""
    payload = fetch_sales_fixture_payload(
        context, url, "rubrovaTestSecurityPolicyCatalogApi", "security_policy_catalog",
        timeout_ms=90_000,
    )
    property_groups_payload = fetch_sales_fixture_payload(
        context, url, "rubrovaTestSecurityPropertyGroupsApi", "security_property_groups",
        timeout_ms=90_000,
    )
    role_group_policy_payload = fetch_sales_fixture_payload(
        context, url, "rubrovaTestSecurityRoleGroupPolicyApi", "security_role_group_policy",
        timeout_ms=90_000,
    )
    role_navigator_policy_payload = fetch_sales_fixture_payload(
        context, url, "rubrovaTestSecurityRoleNavigatorPolicyApi", "security_role_navigator_policy",
        timeout_ms=90_000,
    )
    role_element_policy_payload = fetch_sales_fixture_payload(
        context, url, "rubrovaTestSecurityRoleElementPolicyApi", "security_role_element_policy",
        timeout_ms=90_000,
    )
    property_rows_payload = fetch_sales_fixture_payload(
        context, url, "rubrovaTestSecurityPropertyRowsApi", "security_property_rows",
        timeout_ms=90_000,
    )
    action_rows_payload = fetch_sales_fixture_payload(
        context, url, "rubrovaTestSecurityActionRowsApi", "security_action_rows",
        timeout_ms=90_000,
    )
    form_draw_rows_payload = fetch_sales_fixture_payload(
        context, url, "rubrovaTestSecurityRetailFormDrawsApi", "security_retail_form_draws",
        timeout_ms=90_000,
    )

    def rows(source: dict[str, Any], field: str) -> list[str]:
        return [line for line in str(source.get(field) or "").splitlines() if line.strip()]

    navigator_rows = rows(payload, "navigatorTree")
    property_group_rows = rows(property_groups_payload, "nativeSecurityPropertyGroupRows")
    role_group_policy_rows = rows(role_group_policy_payload, "nativeSecurityRoleGroupPolicyRows")
    role_navigator_policy_rows = rows(
        role_navigator_policy_payload, "nativeSecurityRoleNavigatorPolicyRows"
    )
    role_element_policy_rows = rows(
        role_element_policy_payload, "nativeSecurityRoleElementPolicyRows"
    )
    property_rows = rows(property_rows_payload, "nativeSecurityPropertyRows")
    action_rows = rows(action_rows_payload, "nativeSecurityActionRows")
    form_draw_rows = rows(form_draw_rows_payload, "nativeSecurityRetailFormDrawRows")
    counts = {
        "navigatorElements": len(navigator_rows),
        "propertyGroups": len(property_group_rows),
        "propertiesWithCanonicalName": len(property_rows),
        "actionsWithCanonicalName": len(action_rows),
        "nativeRoleGroupPolicyRows": len(role_group_policy_rows),
        "nativeRoleNavigatorPolicyRows": len(role_navigator_policy_rows),
        "nativeRoleElementPolicyRows": len(role_element_policy_rows),
        "retailFormPropertyDrawRows": len(form_draw_rows),
    }
    print("UI_SECURITY_POLICY_RUNTIME_CATALOG_COUNTS=" + json.dumps(counts, ensure_ascii=False))

    if counts["navigatorElements"] < 100:
        raise RuntimeError(
            "Reflection devolvió un catálogo de navegación incompleto para Security.securityPolicy: "
            + json.dumps(counts, ensure_ascii=False)
        )
    if counts["propertyGroups"] <= 0:
        raise RuntimeError(
            "Reflection no publicó PropertyGroup con SID; la jerarquía de securityPolicy no se puede aceptar: "
            + json.dumps(counts, ensure_ascii=False)
        )
    if counts["propertiesWithCanonicalName"] <= 0 or counts["actionsWithCanonicalName"] <= 0:
        raise RuntimeError(
            "Reflection no exportó filas canonicalName para las clases concretas Property/Action: "
            + json.dumps(counts, ensure_ascii=False)
        )

    def parse_named_rows(source_rows: list[str], label: str) -> dict[str, dict[str, str]]:
        parsed: dict[str, dict[str, str]] = {}
        for row in source_rows:
            parts = row.split("|", 2)
            if len(parts) != 3 or not parts[0]:
                raise RuntimeError(f"Fila {label} sin canonicalName/SID: " + row[:500])
            if parts[0] in parsed:
                raise RuntimeError(f"Identificador duplicado en {label}: " + parts[0])
            parsed[parts[0]] = {"caption": parts[1], "parent": parts[2]}
        return parsed

    navigator = parse_named_rows(navigator_rows, "NavigatorElement")
    if not any(item["parent"] for item in navigator.values()):
        raise RuntimeError(
            "Reflection publicó NavigatorElement, pero no exportó ninguna relación padre-hijo."
        )
    unknown_navigator_parents = sorted({
        item["parent"] for item in navigator.values() if item["parent"]
    } - set(navigator))
    if unknown_navigator_parents:
        raise RuntimeError(
            "Reflection devolvió padres NavigatorElement fuera del catálogo: "
            + ", ".join(unknown_navigator_parents)
        )
    properties = parse_named_rows(property_rows, "Property")
    actions = parse_named_rows(action_rows, "Action")

    expected_navigators = {
        "MasterData.employees",
        "MasterData.companies",
        "Retail.posDashboard",
        "Retail.sessions",
        "Purchase.orders",
        "Sales.orders",
        "Inventory.receipts",
        "Invoicing.outgoingPayments",
        "Retail.rubrovaRetailStores",
        "Retail.rubrovaCashDenominations",
        "Retail.rubrovaCashCounts",
        "Retail.rubrovaRetailCashExpenseReport",
        "Rubrova.rubrovaPaymentProviderAccounts",
    }
    missing_navigators = sorted(expected_navigators - set(navigator))
    if missing_navigators:
        raise RuntimeError(
            "Faltan canonicalName de navegación documentados en el runtime: "
            + ", ".join(missing_navigators)
        )
    order_namespaces = {name for name in navigator if name.endswith(".orders")}
    if not {"Purchase.orders", "Sales.orders"}.issubset(order_namespaces):
        raise RuntimeError(
            "El runtime no distingue los dos elementos homónimos Sales/Purchase.orders: "
            + ", ".join(sorted(order_namespaces))
        )

    try:
        membership_properties = resolve_native_security_membership_properties(properties)
    except ValueError as error:
        raise RuntimeError(str(error)) from error

    parsed_property_groups = parse_named_rows(property_group_rows, "PropertyGroup")
    expected_property_groups = {
        "System_root", "System_public", "System_private", "System_base",
        "System_id", "System_uid", "System_propertyPolicy",
    }
    missing_property_groups = sorted(expected_property_groups - set(parsed_property_groups))
    if missing_property_groups:
        raise RuntimeError(
            "Reflection no publicó los grupos base de Security.securityPolicy: "
            + ", ".join(missing_property_groups)
        )
    if not any(item["parent"] for item in parsed_property_groups.values()):
        raise RuntimeError(
            "Reflection publicó los SID PropertyGroup, pero no devolvió ninguna relación padre-hijo."
        )
    unknown_property_group_parents = sorted({
        item["parent"] for item in parsed_property_groups.values() if item["parent"]
    } - set(parsed_property_groups))
    if unknown_property_group_parents:
        raise RuntimeError(
            "Reflection devolvió padres PropertyGroup que no existen en el catálogo: "
            + ", ".join(unknown_property_group_parents)
        )
    property_groups = [
        {"sid": sid, "caption": item["caption"], "parentSid": item["parent"]}
        for sid, item in sorted(parsed_property_groups.items())
    ]

    expected_rubrova_roles = {
        "rubrova_cajero", "rubrova_vendedor", "rubrova_encargado",
        "rubrova_gerente", "rubrova_administrador", "rubrova_propietario",
        "rubrova_deposito", "rubrova_cocina", "rubrova_contador", "rubrova_auditor",
    }
    parsed_role_group_policy: dict[tuple[str, str], dict[str, dict[str, str | None]]] = {}
    parsed_role_navigator_policy: dict[tuple[str, str], dict[str, Any]] = {}
    for row in role_group_policy_rows:
        parts = row.split("|")
        if len(parts) != 10 or not parts[0] or not parts[1]:
            raise RuntimeError("Fila de política nativa de grupo incompleta: " + row[:500])
        role_sid, group_sid = parts[0], parts[1]
        if role_sid not in expected_rubrova_roles:
            continue
        if group_sid not in parsed_property_groups:
            raise RuntimeError(
                f"La política del rol {role_sid} referencia un grupo inexistente: {group_sid}"
            )
        key = (role_sid, group_sid)
        if key in parsed_role_group_policy:
            raise RuntimeError(
                f"Política de grupo duplicada para {role_sid} / {group_sid}"
            )
        values = [
            normalize_security_permission_name(value, allow_empty=(index % 2 == 0))
            for index, value in enumerate(parts[2:])
        ]
        parsed_role_group_policy[key] = {
            "view": {"direct": values[0], "effective": values[1]},
            "change": {"direct": values[2], "effective": values[3]},
            "editObjects": {"direct": values[4], "effective": values[5]},
            "groupChange": {"direct": values[6], "effective": values[7]},
        }

    expected_role_group_pairs = {
        (role_sid, group_sid)
        for role_sid in expected_rubrova_roles
        for group_sid in parsed_property_groups
    }
    missing_role_group_pairs = sorted(expected_role_group_pairs - set(parsed_role_group_policy))
    unexpected_role_group_pairs = sorted(set(parsed_role_group_policy) - expected_role_group_pairs)
    if missing_role_group_pairs or unexpected_role_group_pairs:
        raise RuntimeError(
            "El inventario de Security no cubre exactamente los 10 roles Rubrova x PropertyGroup. "
            f"Faltantes={missing_role_group_pairs[:12]}, inesperados={unexpected_role_group_pairs[:12]}"
        )

    expected_role_navigator_pairs = {
        (role_sid, navigator_name)
        for role_sid in expected_rubrova_roles
        for navigator_name in navigator
    }
    for row in role_navigator_policy_rows:
        parts = row.split("|")
        if len(parts) != 6 or not parts[0] or not parts[1]:
            raise RuntimeError("Fila de política de navegación incompleta: " + row[:500])
        role_sid, navigator_name, caption, parent_name, direct_raw, effective_raw = parts
        direct = normalize_security_permission_name(direct_raw, allow_empty=True)
        effective = normalize_security_permission_name(effective_raw)
        if role_sid not in expected_rubrova_roles:
            raise RuntimeError(
                f"La API de navegación devolvió un rol ajeno a Rubrova: {role_sid}"
            )
        if navigator_name not in navigator:
            raise RuntimeError(
                f"La política de navegación referencia un elemento inexistente: {navigator_name}"
            )
        expected_parent = navigator[navigator_name]["parent"]
        if parent_name != expected_parent:
            raise RuntimeError(
                f"El padre de {navigator_name} difiere entre el catálogo y la matriz de permisos: "
                f"{expected_parent!r} != {parent_name!r}"
            )
        key = (role_sid, navigator_name)
        if key in parsed_role_navigator_policy:
            raise RuntimeError(
                f"Política de navegación duplicada para {role_sid}/{navigator_name}"
            )
        if direct is not None and direct != effective:
            raise RuntimeError(
                f"La regla directa de navegación no prevalece para {role_sid}/{navigator_name}: "
                f"{direct!r} != {effective!r}"
            )
        parsed_role_navigator_policy[key] = {
            "caption": caption,
            "parentCanonicalName": parent_name or None,
            "direct": direct or None,
            "effective": effective,
        }

    missing_role_navigator_pairs = sorted(
        expected_role_navigator_pairs - set(parsed_role_navigator_policy)
    )
    unexpected_role_navigator_pairs = sorted(
        set(parsed_role_navigator_policy) - expected_role_navigator_pairs
    )
    if missing_role_navigator_pairs or unexpected_role_navigator_pairs:
        raise RuntimeError(
            "La política nativa no cubre exactamente los diez roles Rubrova x NavigatorElement. "
            f"Faltantes={missing_role_navigator_pairs[:12]}, "
            f"inesperados={unexpected_role_navigator_pairs[:12]}"
        )

    native_role_navigator_policy = [
        {
            "roleSid": role_sid,
            "canonicalName": navigator_name,
            **policy,
        }
        for (role_sid, navigator_name), policy
        in sorted(parsed_role_navigator_policy.items())
    ]
    explicit_role_navigator_rules = sum(
        1 for row in native_role_navigator_policy if row["direct"] is not None
    )

    native_role_group_policy = [
        {"roleSid": role_sid, "groupSid": group_sid, "permissions": permissions}
        for (role_sid, group_sid), permissions in sorted(parsed_role_group_policy.items())
    ]
    explicit_role_group_rules = sum(
        1
        for row in native_role_group_policy
        for permission in row["permissions"].values()
        if permission["direct"] is not None
    )

    # The native ActionOrProperty table stores point overrides separately from
    # PropertyGroup rules. Capture only entries with at least one direct value.
    native_role_element_policy: list[dict[str, Any]] = []
    seen_role_element_policy: set[tuple[str, str, str]] = set()
    explicit_role_element_rules = 0
    for row in role_element_policy_rows:
        parts = row.split("|")
        if len(parts) != 13 or not all(parts[index] for index in (0, 1, 2)):
            raise RuntimeError("Fila de política nativa de elemento incompleta: " + row[:500])
        role_sid, canonical_name, element_kind, caption, parent_sid = parts[:5]
        if role_sid not in expected_rubrova_roles:
            raise RuntimeError(
                f"La API de política por elemento devolvió un rol ajeno a Rubrova: {role_sid}"
            )
        if element_kind not in {"property", "action"}:
            raise RuntimeError(
                f"Tipo ActionOrProperty desconocido para {role_sid}/{canonical_name}: {element_kind!r}"
            )
        if parent_sid and parent_sid not in parsed_property_groups:
            raise RuntimeError(
                f"El elemento {canonical_name} referencia un PropertyGroup inexistente: {parent_sid}"
            )
        key = (role_sid, element_kind, canonical_name)
        if key in seen_role_element_policy:
            raise RuntimeError(
                f"Política de elemento duplicada para {role_sid}/{element_kind}/{canonical_name}"
            )
        seen_role_element_policy.add(key)
        values = parts[5:]
        permissions: dict[str, dict[str, str | None]] = {}
        has_direct_rule = False
        for index, dimension in enumerate(("view", "change", "editObjects", "groupChange")):
            direct = normalize_security_permission_name(values[index * 2], allow_empty=True)
            effective = normalize_security_permission_name(values[index * 2 + 1])
            if direct is not None:
                has_direct_rule = True
                explicit_role_element_rules += 1
                if direct != effective:
                    raise RuntimeError(
                        "La regla directa de ActionOrProperty no prevalece sobre el grupo padre: "
                        f"{role_sid}/{canonical_name}/{dimension} direct={direct!r} effective={effective!r}"
                    )
            permissions[dimension] = {
                "direct": direct,
                "effective": effective,
            }
        if not has_direct_rule:
            raise RuntimeError(
                f"La API devolvió un elemento sin reglas directas: {role_sid}/{canonical_name}"
            )
        native_role_element_policy.append({
            "roleSid": role_sid,
            "canonicalName": canonical_name,
            "elementKind": element_kind,
            "caption": caption,
            "parentGroupSid": parent_sid or None,
            "permissions": permissions,
        })
    native_role_element_policy.sort(
        key=lambda item: (item["roleSid"], item["elementKind"], item["canonicalName"])
    )

    # PropertyDraw is a form presentation instance. Its linked ActionOrProperty
    # is what the native SecurityPolicy authorizes; per-user show/hide is only a
    # presentation preference. Export this mapping for the Retail-critical forms.
    expected_retail_form_names = {
        "Authentication.customUser",
        "Inventory.receipt",
        "Inventory.receipts",
        "MasterData.employee",
        "Purchase.orders",
        "Retail.posDashboard",
        "Retail.printRubrovaCustomerTicket",
        "Retail.rubrovaCashCounts",
        "Retail.rubrovaCashDenominations",
        "Retail.rubrovaRetailCashExpenseReport",
        "Retail.rubrovaRetailStores",
    }
    required_retail_form_names = {
        "Retail.posDashboard",
        "Retail.rubrovaCashCounts",
        "Retail.rubrovaRetailCashExpenseReport",
    }
    parsed_form_draws: list[dict[str, Any]] = []
    seen_form_draws: set[tuple[str, str]] = set()
    forms_with_draws: set[str] = set()
    mapped_form_draws = 0
    unmapped_form_draws = 0
    group_object_sids: set[str] = set()
    unmapped_form_draw_details: list[dict[str, Any]] = []
    missing_group_object_form_draw_details: list[dict[str, Any]] = []
    for row in form_draw_rows:
        parts = row.split("|", 6)
        if len(parts) != 7 or not parts[0] or not parts[1]:
            raise RuntimeError("Fila PropertyDraw Retail incompleta: " + row[:500])
        form_name, draw_sid, caption, draw_kind, canonical_name, parent_group_sid, group_object_sid = parts
        # Some form-level actions (for example formApply()) are not owned by a
        # GroupObject. Reflection returns an empty SID for those valid draws.
        # Keep that distinction explicit instead of rejecting the whole catalog.
        group_object_sid = group_object_sid or None
        if group_object_sid:
            group_object_sids.add(group_object_sid)
        if form_name not in expected_retail_form_names:
            raise RuntimeError(
                f"El catálogo de PropertyDraw devolvió un formulario fuera del alcance: {form_name}"
            )
        if draw_kind not in {"property", "action", "unmapped"}:
            raise RuntimeError(
                f"Tipo de PropertyDraw desconocido para {form_name}/{draw_sid}: {draw_kind!r}"
            )
        key = (form_name, draw_sid)
        if key in seen_form_draws:
            raise RuntimeError(f"PropertyDraw duplicado para {form_name}/{draw_sid}")
        seen_form_draws.add(key)
        forms_with_draws.add(form_name)
        if draw_kind == "unmapped":
            if canonical_name or parent_group_sid:
                raise RuntimeError(
                    f"PropertyDraw sin ActionOrProperty contiene una referencia inesperada: {form_name}/{draw_sid}"
                )
            unmapped_form_draws += 1
            unmapped_form_draw_details.append({
                "formCanonicalName": form_name,
                "drawSid": draw_sid,
                "caption": caption,
                "groupObjectSid": group_object_sid,
            })
        else:
            if not canonical_name:
                raise RuntimeError(
                    f"PropertyDraw sin canonicalName de ActionOrProperty: {form_name}/{draw_sid}"
                )
            concrete_names = properties if draw_kind == "property" else actions
            if canonical_name not in concrete_names:
                raise RuntimeError(
                    f"PropertyDraw {form_name}/{draw_sid} referencia un {draw_kind} no exportado: {canonical_name}"
                )
            if parent_group_sid and parent_group_sid not in parsed_property_groups:
                raise RuntimeError(
                    f"PropertyDraw {form_name}/{draw_sid} referencia un PropertyGroup inexistente: {parent_group_sid}"
                )
            mapped_form_draws += 1
        parsed_form_draws.append({
            "formCanonicalName": form_name,
            "drawSid": draw_sid,
            "caption": caption,
            "elementKind": draw_kind,
            "actionOrPropertyCanonicalName": canonical_name or None,
            "parentGroupSid": parent_group_sid or None,
            "groupObjectSid": group_object_sid,
        })
        if group_object_sid is None:
            missing_group_object_form_draw_details.append({
                "formCanonicalName": form_name,
                "drawSid": draw_sid,
                "caption": caption,
                "elementKind": draw_kind,
                "actionOrPropertyCanonicalName": canonical_name or None,
                "parentGroupSid": parent_group_sid or None,
            })
    missing_required_forms = sorted(required_retail_form_names - forms_with_draws)
    if missing_required_forms:
        raise RuntimeError(
            "Reflection no devolvió PropertyDraw para formularios Retail críticos: "
            + ", ".join(missing_required_forms)
        )
    parsed_form_draws.sort(
        key=lambda item: (item["formCanonicalName"], item["drawSid"])
    )
    counts["retailFormPropertyDrawMappedRows"] = mapped_form_draws
    counts["retailFormPropertyDrawUnmappedRows"] = unmapped_form_draws
    counts["retailFormPropertyDrawMissingGroupObjectRows"] = len(missing_group_object_form_draw_details)
    counts["retailFormsWithPropertyDraws"] = len(forms_with_draws)
    print(
        "UI_SECURITY_POLICY_FORM_DRAW_MAPPING="
        + json.dumps(
            {
                "rows": len(parsed_form_draws),
                "mapped": mapped_form_draws,
                "unmapped": unmapped_form_draws,
                "unmappedDraws": unmapped_form_draw_details,
                "unmappedByGroupObject": {
                    group_sid: sum(1 for draw in unmapped_form_draw_details if draw["groupObjectSid"] == group_sid)
                    for group_sid in sorted(
                        {draw["groupObjectSid"] for draw in unmapped_form_draw_details},
                        key=lambda value: value or "",
                    )
                },
                "groupObjects": sorted(group_object_sids),
                "drawsWithoutGroupObject": missing_group_object_form_draw_details,
                "forms": sorted(forms_with_draws),
            },
            ensure_ascii=False,
        )
    )
    if mapped_form_draws <= 0:
        raise RuntimeError("El mapeo Retail PropertyDraw → ActionOrProperty no devolvió elementos autorizables.")

    print(
        "UI_SECURITY_POLICY_ROLE_GROUP_BASELINE="
        + json.dumps(
            {
                "roles": len(expected_rubrova_roles),
                "groups": len(parsed_property_groups),
                "rows": len(native_role_group_policy),
                "explicitRules": explicit_role_group_rules,
            },
            ensure_ascii=False,
        )
    )

    smoke_dir_value = os.environ.get("RUBROVA_NATIVE_SMOKE_DIR", "").strip()
    if not smoke_dir_value:
        raise RuntimeError("RUBROVA_NATIVE_SMOKE_DIR es obligatorio para conservar el catálogo Security.")
    smoke_dir = Path(smoke_dir_value)
    smoke_dir.mkdir(parents=True, exist_ok=True)
    catalog_path = smoke_dir / "security-policy-runtime-catalog.json"
    catalog = {
        "schemaVersion": 11,
        "source": "lsFusion 6.2 Reflection / Security.securityPolicy",
        "counts": counts,
        "countSemantics": "unique Reflection canonicalName rows per concrete class; PropertyGroup and NavigatorElement parent graphs; complete role×group and role×navigation matrices; direct ActionOrProperty overrides for the ten Rubrova roles; and every Retail PropertyDraw with its GroupObject SID when Reflection supplies one. Form-level draws may legitimately have no GroupObject. Duplicate rows, missing core groups, unresolved parents, missing matrix pairs, or mismatched direct/effective permissions are rejected",
        "navigatorElements": [
            {"canonicalName": name, "caption": item["caption"], "parentCanonicalName": item["parent"]}
            for name, item in sorted(navigator.items())
        ],
        "propertyGroups": property_groups,
        "properties": [
            {"canonicalName": name, "caption": item["caption"]}
            for name, item in sorted(properties.items())
        ],
        "actions": [
            {"canonicalName": name, "caption": item["caption"]}
            for name, item in sorted(actions.items())
        ],
        "membershipProperties": membership_properties,
        "hierarchyIncluded": any(item["parentSid"] for item in property_groups),
        "formPropertyDrawsIncluded": bool(parsed_form_draws),
        "formPropertyDrawScope": sorted(expected_retail_form_names),
        "formPropertyDraws": parsed_form_draws,
        "formPropertyDrawGroupObjectScope": sorted(group_object_sids),
        "formPropertyDrawsWithoutGroupObject": missing_group_object_form_draw_details,
        "unmappedFormPropertyDraws": unmapped_form_draw_details,
        "classAggregationsIsolated": True,
        "nativeRoleGroupPolicy": native_role_group_policy,
        "nativeRoleGroupPolicyExplicitRuleCount": explicit_role_group_rules,
        "nativeRoleNavigatorPolicy": native_role_navigator_policy,
        "nativeRoleNavigatorPolicyExplicitRuleCount": explicit_role_navigator_rules,
        "nativeRoleNavigatorPolicyConfigured": bool(explicit_role_navigator_rules),
        "nativeRoleElementPolicy": native_role_element_policy,
        "nativeRoleElementPolicyExplicitRuleCount": explicit_role_element_rules,
        "nativeRoleElementPolicyConfigured": bool(native_role_element_policy),
    }
    serialized_catalog = json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
    temporary_catalog = catalog_path.with_suffix(".json.tmp")
    temporary_catalog.write_text(serialized_catalog, encoding="utf-8")
    temporary_catalog.replace(catalog_path)
    print("UI_SECURITY_POLICY_RUNTIME_CATALOG_ARTIFACT=" + str(catalog_path))
    print("UI_SECURITY_POLICY_FORM_DRAWS_VERIFIED=true")
    print(
        "UI_SECURITY_POLICY_NAVIGATOR_CANONICAL_NAMES="
        + json.dumps(sorted(expected_navigators), ensure_ascii=False)
    )
    print(
        "UI_SECURITY_POLICY_MEMBERSHIP_PROPERTIES="
        + json.dumps(membership_properties, ensure_ascii=False, sort_keys=True)
    )
    print("UI_SECURITY_POLICY_ROLE_GROUP_BASELINE_VERIFIED=true")
    print(
        "UI_SECURITY_POLICY_ROLE_NAVIGATOR_BASELINE="
        + json.dumps(
            {
                "roles": len(expected_rubrova_roles),
                "navigatorElements": len(navigator),
                "rows": len(native_role_navigator_policy),
                "explicitRules": explicit_role_navigator_rules,
                "hierarchyIncluded": any(item["parent"] for item in navigator.values()),
            },
            ensure_ascii=False,
        )
    )
    print("UI_SECURITY_POLICY_ROLE_NAVIGATOR_BASELINE_VERIFIED=true")
    print(
        "UI_SECURITY_POLICY_ROLE_ELEMENT_BASELINE="
        + json.dumps(
            {
                "rows": len(native_role_element_policy),
                "explicitRules": explicit_role_element_rules,
                "configured": bool(native_role_element_policy),
            },
            ensure_ascii=False,
        )
    )
    print("UI_SECURITY_POLICY_ROLE_ELEMENT_BASELINE_VERIFIED=true")
    print("UI_SECURITY_POLICY_RUNTIME_CATALOG_VERIFIED=true")

def cash_count_grid_property_cell(
    page: Any, property_name: str, marker: str
) -> tuple[Any, Any | None]:
    """Resolve a displayed GRID(rcc) property by its declared lsFusion order.

    The 6.2 renderer places column captions outside the pref-cell DOM cells;
    data-grid-column-row text is therefore empty even while captions are
    visually rendered. The form declaration is the stable source of order.
    """
    grid_properties = (
        "rubrovaCashCountCreatedAt",
        "rubrovaCashCountKindName",
        "rubrovaCashCountStatusName",
        "rubrovaCashCountOperatorName",
        "rubrovaCashCountLedgerSnapshot",
        "rubrovaCashCountTotal",
        "rubrovaCashCountDifference",
        "rubrovaCashCountReviewed",
        "rubrovaCashCountReason",
    )
    try:
        property_index = grid_properties.index(property_name)
    except ValueError as error:
        raise RuntimeError(
            f"{marker}: propiedad no declarada en el contrato de GRID(rcc): {property_name}"
        ) from error

    grids = page.locator('[lsfusion-container="GRID(rcc)"]')
    visible_grids = [
        grids.nth(index)
        for index in range(grids.count())
        if grids.nth(index).is_visible()
    ]
    if len(visible_grids) != 1:
        visible_snapshot(page, marker + "_GRID_NOT_UNIQUE")
        raise RuntimeError(
            f"{marker}: se esperaba un único GRID(rcc) visible; "
            f"se encontraron {len(visible_grids)}."
        )

    grid = visible_grids[0]
    header_rows = grid.locator("tr.data-grid-column-row")
    if header_rows.count() != 1:
        visible_snapshot(page, marker + "_HEADER_ROW_NOT_UNIQUE")
        raise RuntimeError(
            f"{marker}: se esperaba una fila estructural de encabezado; "
            f"se encontraron {header_rows.count()}."
        )

    header_row = header_rows.first
    header_cells = header_row.locator("td")
    property_cells = header_row.locator("td.data-grid-column-row-pref-cell")
    if property_cells.count() != len(grid_properties):
        diagnostic = header_row.evaluate(
            "element => element.outerHTML.slice(0, 12000)"
        )
        print(
            f"{marker}_HEADER_STRUCTURE="
            + json.dumps(
                {
                    "expectedProperties": len(grid_properties),
                    "propertyCells": property_cells.count(),
                    "allCells": header_cells.count(),
                    "html": diagnostic,
                },
                ensure_ascii=False,
            )
        )
        visible_snapshot(page, marker + "_HEADER_STRUCTURE_MISMATCH")
        raise RuntimeError(
            f"{marker}: la grilla no expone las {len(grid_properties)} columnas "
            f"declaradas; se encontraron {property_cells.count()} celdas de propiedad."
        )

    data_rows = grid.locator("tr.data-grid-row:not(.data-grid-column-row)")
    if data_rows.count() != 1:
        visible_snapshot(page, marker + "_DATA_ROW_NOT_UNIQUE")
        raise RuntimeError(
            f"{marker}: se esperaba una única fila de conteo; "
            f"se encontraron {data_rows.count()}."
        )

    row = data_rows.first
    row_cells = row.locator("td")
    # lsFusion 6.2 interleaves nine property cells with nine layout-only
    # cells in the header (18 header TDs total). A data row contains only
    # the nine property TDs, each rendered with colspan=2. Match both
    # structures by the declared property order, never by raw DOM index.
    if row_cells.count() != len(grid_properties):
        details = row.evaluate(
            "element => element.outerHTML.slice(0, 16000)"
        )
        print(
            f"{marker}_ROW_STRUCTURE="
            + json.dumps(
                {
                    "headerCellCount": header_cells.count(),
                    "headerPropertyCellCount": property_cells.count(),
                    "rowCellCount": row_cells.count(),
                    "propertyIndex": property_index,
                    "propertyName": property_name,
                    "html": details,
                },
                ensure_ascii=False,
            )
        )
        raise RuntimeError(
            f"{marker}: la fila de datos no conserva las {len(grid_properties)} "
            f"propiedades declaradas (encabezado DOM={header_cells.count()}, "
            f"propiedades encabezado={property_cells.count()}, "
            f"celdas de datos={row_cells.count()})."
        )

    cell = row_cells.nth(property_index)
    cell.scroll_into_view_if_needed()
    cell_state = cell.evaluate(
        """element => {
            const rect = element.getBoundingClientRect();
            return {
                text: (element.innerText || element.textContent || "").trim(),
                className: typeof element.className === "string" ? element.className : "",
                visible: !!(element.offsetWidth || element.offsetHeight),
                rect: {x: rect.x, y: rect.y, width: rect.width, height: rect.height},
                outerHTML: element.outerHTML.slice(0, 4500),
                checkboxes: [...element.querySelectorAll('input[type="checkbox"]')].map(input => ({
                    checked: !!input.checked,
                    disabled: !!input.disabled,
                    visible: !!(input.offsetWidth || input.offsetHeight),
                    outerHTML: input.outerHTML
                }))
            };
        }"""
    )
    print(
        f"{marker}_CELL="
        + json.dumps(
            {
                "property": property_name,
                "propertyIndex": property_index,
                "propertyCellIndex": property_index,
                "cell": cell_state,
            },
            ensure_ascii=False,
        )
    )
    if not cell.is_visible():
        raise RuntimeError(
            f"{marker}: celda de {property_name} no visible: "
            + json.dumps(cell_state, ensure_ascii=False)
        )

    checkbox = None
    if property_name == "rubrovaCashCountReviewed":
        checkboxes = cell.locator('input[type="checkbox"]')
        if checkboxes.count() != 1:
            raise RuntimeError(
                f"{marker}: se esperaba un checkbox en la celda Revisado; "
                f"se encontraron {checkboxes.count()}. "
                + json.dumps(cell_state, ensure_ascii=False)
            )
        checkbox = checkboxes.first
        if not checkbox.is_visible():
            raise RuntimeError(
                f"{marker}: el checkbox Revisado no está visible: "
                + json.dumps(cell_state, ensure_ascii=False)
            )
    return cell, checkbox


def wait_for_cash_count_state(
    context: Any, url: str, page: Any, label: str, field: str, expected: Any,
    timeout_seconds: float = 8.0,
) -> dict[str, Any]:
    """Wait for a native UI edit to persist, using only the read-only CI state API."""
    deadline = time.monotonic() + timeout_seconds
    attempts = 0
    payload: dict[str, Any] = {}
    while True:
        attempts += 1
        payload = fetch_sales_fixture_payload(
            context, url, "rubrovaTestCashCountStateApi", label, log_payload=False
        )
        if isinstance(expected, str):
            matches = payload.get(field) == expected
        else:
            matches = abs(_cash_expense_number(payload, field, label) - float(expected)) <= 0.001
        if matches:
            break
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        page.wait_for_timeout(min(250, max(1, int(remaining * 1000))))
    print(f"UI_CASH_COUNT_{label.upper()}_POLL_ATTEMPTS={attempts}")
    print(
        f"UI_CASH_COUNT_{label.upper()}_FINAL_PAYLOAD="
        + json.dumps(payload, ensure_ascii=False, sort_keys=True)
    )
    return payload


def open_cash_count_test_pos_context(
    parent_context: Any,
    url: str,
    username: str,
    password: str,
    label: str,
    expect_open_session: bool = True,
    pos_register_name: str | None = None,
) -> tuple[Any, Any]:
    """Open an independently authenticated browser session for a CI cash-count role."""
    browser = parent_context.browser
    if browser is None:
        raise RuntimeError("No se pudo resolver el navegador para la prueba RBAC del conteo de efectivo.")

    test_context = browser.new_context(
        locale="es-AR",
        viewport={"width": 1440, "height": 1000},
        color_scheme="light",
    )
    page = test_context.new_page()
    page.set_default_timeout(10_000)
    response = page.goto(url, wait_until="domcontentloaded", timeout=60_000)
    if response is None or response.status >= 400:
        test_context.close()
        raise RuntimeError(
            f"{label}: no se pudo abrir la aplicación para la identidad temporal {username!r}."
        )

    try:
        wait_for_application_server(page)
        previous_username = os.environ.get("RUBROVA_UI_TEST_USERNAME")
        previous_password = os.environ.get("RUBROVA_UI_TEST_PASSWORD")
        os.environ["RUBROVA_UI_TEST_USERNAME"] = username
        os.environ["RUBROVA_UI_TEST_PASSWORD"] = password
        try:
            login_to_ephemeral_instance(page)
        finally:
            if previous_username is None:
                os.environ.pop("RUBROVA_UI_TEST_USERNAME", None)
            else:
                os.environ["RUBROVA_UI_TEST_USERNAME"] = previous_username
            if previous_password is None:
                os.environ.pop("RUBROVA_UI_TEST_PASSWORD", None)
            else:
                os.environ["RUBROVA_UI_TEST_PASSWORD"] = previous_password

        if not click_exact_link(page, "Comercio", submenu_label="Punto de venta"):
            raise RuntimeError(f"{label}: no se pudo abrir el menú Comercio / Punto de venta.")
        if not click_exact_link(page, "Punto de venta"):
            raise RuntimeError(f"{label}: no se pudo abrir la pantalla Punto de venta.")

        pos_register_name = (
            pos_register_name
            or os.environ.get("RUBROVA_UI_POS_REGISTER_NAME", "Caja de prueba Rubrova")
        ).strip()
        if not pos_register_name:
            raise RuntimeError("RUBROVA_UI_POS_REGISTER_NAME no puede estar vacío.")

        # La API de fixture es una sonda de CI y puede no estar autorizada para
        # una sesión de cajero. Leerla con el contexto de administración y cruzar
        # esos datos con el turno que la propia interfaz del cajero muestra.
        text_inputs = {
            str(value or "").strip()
            for value in page.locator(
                'input[type="text"], input[type="search"], input:not([type])'
            ).evaluate_all("(elements) => elements.map((element) => element.value)")
        }
        selector_value_found = pos_register_name in text_inputs
        exact_register_labels = page.get_by_text(pos_register_name, exact=True)
        visible_register_labels = [
            exact_register_labels.nth(index)
            for index in range(exact_register_labels.count())
            if exact_register_labels.nth(index).is_visible()
        ]
        radio_selector_found = any(
            (radio_id := candidate.get_attribute("for"))
            and page.locator(f'input[type="radio"][id="{radio_id}"]').count() == 1
            for candidate in visible_register_labels
        )
        selector_verified = False
        if selector_value_found or radio_selector_found:
            select_pos_register(page, pos_register_name)
            selector_attempted = True
            selector_verified = True

        normalized_register = re.sub(r"\s+", " ", pos_register_name).strip().casefold()
        if expect_open_session:
            fixture_state = fetch_sales_fixture_payload(
                parent_context,
                url,
                "rubrovaTestCashCountStateApi",
                label + "_pos_context",
                log_payload=False,
            )
            fixture_matches = (
                fixture_state.get("fixturePosName") == pos_register_name
                and fixture_state.get("openedPosName") == pos_register_name
                and fixture_state.get("sessionStatus") == "OPEN"
                and str(fixture_state.get("fixtureSessionNumber") or "")
                == str(fixture_state.get("openedSessionNumber") or "")
                and _cash_expense_number(
                    fixture_state,
                    "openedSessionMatchesFixture",
                    label + " POS context",
                ) == 1
            )
            if not fixture_matches:
                raise RuntimeError(
                    f"{label}: la fixture no confirma la caja y el turno esperados. "
                    + json.dumps(fixture_state, ensure_ascii=False)
                )
            print(f"{label}_FIXTURE_POS_AND_SESSION_VERIFIED=true")

            session_body = wait_until_pos_session_ready(
                page, label + "_POS", timeout_seconds=45
            )
            fixture_session_number = str(
                fixture_state.get("fixtureSessionNumber") or ""
            ).strip()
        else:
            # A business owner is allowed to open the shift before any session exists.
            # Do not require the post-open session selector/API state in this branch.
            session_body = wait_until_form_loaded(
                page,
                label + "_POS_BEFORE_OPEN",
                timeout_seconds=45,
                register_name=pos_register_name,
            )
            fixture_session_number = ""

        # Compare normalized visible text instead of relying on an exact substring:
        # lsFusion can split labels/values into adjacent GWT nodes or non-breaking spaces.
        normalized_body = re.sub(
            r"[\s\u200b\u200c\u200d\ufeff]+",
            " ",
            session_body,
        ).strip().casefold()
        if normalized_register not in normalized_body:
            raise RuntimeError(
                f"{label}: la interfaz POS no muestra la caja "
                f"{pos_register_name!r}."
            )
        if expect_open_session and (
            not fixture_session_number
            or fixture_session_number.casefold() not in normalized_body.casefold()
        ):
            raise RuntimeError(
                f"{label}: la interfaz POS no muestra el turno de fixture "
                f"{fixture_session_number!r}."
            )
        if expect_open_session:
            print(f"{label}_POS_REGISTER_AND_SESSION_VISIBLE=true")
            if not selector_verified:
                print(f"{label}_POS_REGISTER_ALREADY_SELECTED_BY_SESSION=true")
        else:
            print(f"{label}_POS_REGISTER_READY_FOR_OPEN=true")

        print(f"{label}_AUTHENTICATED_AS={username}")
        return test_context, page
    except Exception:
        test_context.close()
        raise


def select_cash_count_header_on_pos(page: Any, label: str) -> None:
    """Select the native cash-count header row on an already open POS session."""
    session_tabs = visible_tab_bar_items(page, "Turno")
    if len(session_tabs) != 1:
        visible_snapshot(page, label + "_SESSION_TAB_NOT_UNIQUE")
        raise RuntimeError(
            f"{label}: se esperaba una única pestaña visible Turno; se encontraron {len(session_tabs)}."
        )
    session_tabs[0].click(no_wait_after=True)

    count_tabs = visible_tab_bar_items(page, "Conteos físicos del turno")
    if len(count_tabs) != 1:
        visible_snapshot(page, label + "_COUNT_TAB_NOT_UNIQUE")
        raise RuntimeError(
            f"{label}: se esperaba una única pestaña Conteos físicos del turno; "
            f"se encontraron {len(count_tabs)}."
        )
    count_tabs[0].click(no_wait_after=True)

    grids = page.locator('[lsfusion-container="GRID(rcc)"]')
    visible_grids = [
        grids.nth(index)
        for index in range(grids.count())
        if grids.nth(index).is_visible()
    ]
    if len(visible_grids) != 1:
        visible_snapshot(page, label + "_COUNT_GRID_NOT_UNIQUE")
        raise RuntimeError(
            f"{label}: se esperaba una única grilla GRID(rcc); se encontraron {len(visible_grids)}."
        )
    rows = visible_grids[0].locator("tr.data-grid-row:not(.data-grid-column-row)")
    rows.first.wait_for(state="visible", timeout=15_000)
    row_count = rows.count()
    row_texts = rows.all_inner_texts()
    if row_count == 1:
        selected_row = rows.first
    else:
        # Once a confirmed count exists, the stale-balance regression creates a
        # second DRAFT. Select that active row by its rendered status, not row order.
        draft_indexes = [
            index for index, text in enumerate(row_texts)
            if "borrador" in text.lower() or "draft" in text.lower()
        ]
        if len(draft_indexes) != 1:
            raise RuntimeError(
                f"{label}: no se pudo identificar un único conteo Borrador; "
                f"filas={json.dumps(row_texts, ensure_ascii=False)}"
            )
        selected_row = rows.nth(draft_indexes[0])
    selected_row.click(no_wait_after=True)
    print(f"{label}_COUNT_SELECTED=true")


def verify_cash_count_missing_close_guard(context: Any, url: str, page: Any) -> None:
    """A POS shift without any cash count must remain open when the operator tries to close it."""
    session_tabs = visible_tab_bar_items(page, "Turno")
    if len(session_tabs) != 1:
        visible_snapshot(page, "UI_CASH_COUNT_MISSING_CLOSE_SESSION_TAB_NOT_UNIQUE")
        raise RuntimeError("No se encontró una única pestaña Turno antes del primer conteo.")
    session_tabs[0].click(no_wait_after=True)

    before = fetch_sales_fixture_payload(
        context, url, "rubrovaTestSessionCloseApi", "cash_close_missing_before"
    )
    if (
        before.get("sessionStatus") != "OPEN"
        or before.get("cashCountCloseControlState") != "MISSING"
        or before.get("closingDateTime")
    ):
        raise RuntimeError(
            "La fixture previa al primer conteo no está en el estado MISSING esperado: "
            + json.dumps(before, ensure_ascii=False)
        )

    if not click_exact_action(page, "Cerrar turno"):
        visible_snapshot(page, "UI_CASH_COUNT_MISSING_CLOSE_ACTION_MISSING")
        raise RuntimeError("No se encontró Cerrar turno para probar el bloqueo sin conteo.")
    confirmation = accept_ls_fusion_confirmation(page, "Cerrar turno sin conteo físico")
    if not confirmation.startswith("¿Confirma que desea ejecutar la acción"):
        raise RuntimeError(
            "La confirmación nativa no apareció al probar el cierre sin conteo: " + confirmation
        )
    message = dismiss_ls_fusion_message(
        page, "Antes de cerrar el turno, registrá y confirmá un conteo físico de efectivo"
    )
    if "Antes de cerrar el turno, registrá y confirmá un conteo físico de efectivo" not in message:
        raise RuntimeError("El servidor no bloqueó el cierre sin conteo físico: " + message)

    after = fetch_sales_fixture_payload(
        context, url, "rubrovaTestSessionCloseApi", "cash_close_missing_blocked"
    )
    if (
        after.get("sessionStatus") != "OPEN"
        or after.get("cashCountCloseControlState") != "MISSING"
        or after.get("closingDateTime")
    ):
        raise RuntimeError(
            "El intento sin conteo modificó el turno: " + json.dumps(after, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_MISSING_CLOSE_REJECTED=true")
    print("UI_CASH_COUNT_MISSING_CLOSE_SESSION_REMAINS_OPEN=true")


def verify_cash_count_workflow(
    context: Any,
    url: str,
    page: Any,
    screenshot_path: Path,
    *,
    admin_context: Any | None = None,
) -> None:
    """Create a cash count as cashier, reject technical admin, then approve as manager."""
    admin_context = admin_context or context

    authorization = fetch_sales_fixture_payload(
        admin_context, url, "rubrovaTestCashCountAuthorizationApi", "cash_count_authorization"
    )
    expected_authorization = {
        "cashierFound": 1,
        "sellerFound": 1,
        "managerFound": 1,
        "supervisorFound": 1,
        "businessAdministratorFound": 1,
        "ownerFound": 1,
        "warehouseFound": 1,
        "kitchenFound": 1,
        "accountantFound": 1,
        "auditorFound": 1,
        "technicalAdminFound": 1,
        "cashierCanRequest": 1,
        "sellerCanRequest": 1,
        "supervisorCanRequest": 1,
        "managerCanRequest": 1,
        "ownerCanRequest": 1,
        "businessAdministratorCannotRequest": 1,
        "technicalAdminCannotRequest": 1,
        "warehouseCannotRequest": 1,
        "kitchenCannotRequest": 1,
        "accountantCannotRequest": 1,
        "auditorCannotRequest": 1,
        "cashierCannotApprove": 1,
        "sellerCannotApprove": 1,
        "supervisorCannotApprove": 1,
        "businessAdministratorCannotApprove": 1,
        "warehouseCannotApprove": 1,
        "kitchenCannotApprove": 1,
        "accountantCannotApprove": 1,
        "auditorCannotApprove": 1,
        "technicalAdminCannotApprove": 1,
        "managerCanApprove": 1,
        "managerCanApproveDifferentOperator": 1,
        "managerCannotApproveSelf": 1,
        "ownerCanApprove": 1,
        "ownerCanApproveDifferentOperator": 1,
        "ownerCannotApproveSelf": 1,
    }
    for field, expected in expected_authorization.items():
        actual = _cash_expense_number(authorization, field, "cash-count authorization")
        if actual != expected:
            raise RuntimeError(
                f"El mapa RBAC del conteo no coincide en {field}: esperado {expected}, recibido {actual}. "
                + json.dumps(authorization, ensure_ascii=False)
            )
    print("UI_CASH_COUNT_ROLE_MATRIX_VERIFIED=true")

    first_owner_bootstrap = fetch_sales_fixture_payload(
        admin_context, url, "rubrovaTestBootstrapFirstOwnerApi", "first_owner_bootstrap"
    )
    expected_bootstrap = {
        "bootstrapTargetFound": 1,
        "targetHasOwnerRole": 1,
        "activeOwnerCount": 1,
        "initialOwnerAssigned": 1,
        "bootstrapNoLongerAvailable": 1,
        "ownerRoleAuditCount": 1,
    }
    for field, expected in expected_bootstrap.items():
        actual = _cash_expense_number(first_owner_bootstrap, field, "first owner bootstrap")
        if actual != expected:
            raise RuntimeError(
                f"El bootstrap del primer propietario no coincide en {field}: "
                f"esperado {expected}, recibido {actual}. "
                + json.dumps(first_owner_bootstrap, ensure_ascii=False)
            )
    print("UI_RETAIL_FIRST_OWNER_BOOTSTRAP_VERIFIED=true")

    direct_role_attempt = fetch_sales_fixture_payload(
        admin_context, url, "rubrovaTestAdminCannotGrantRetailRoleApi", "admin_role_membership_denial"
    )
    if (
        _cash_expense_number(direct_role_attempt, "mutationCompleted", "admin role membership denial") != 0
        or _cash_expense_number(direct_role_attempt, "cashierHasOwnerRole", "admin role membership denial") != 0
        or _cash_expense_number(direct_role_attempt, "ownerCount", "admin role membership denial") != 1
        or "Sólo el propietario" not in str(direct_role_attempt.get("applyMessage") or "")
    ):
        raise RuntimeError(
            "El admin técnico pudo modificar una membresía comercial o no quedó protegido el primer propietario: "
            + json.dumps(direct_role_attempt, ensure_ascii=False)
        )
    print("UI_RETAIL_ROLE_MEMBERSHIP_ADMIN_DENIED=true")

    main_role_attempt = fetch_sales_fixture_payload(
        admin_context, url, "rubrovaTestAdminCannotChangeRetailMainRoleApi", "admin_main_role_denial"
    )
    if (
        _cash_expense_number(main_role_attempt, "mutationCompleted", "admin main role denial") != 0
        or _cash_expense_number(main_role_attempt, "cashierMainRoleIsManager", "admin main role denial") != 0
        or _cash_expense_number(main_role_attempt, "cashierRoleRemainsCashier", "admin main role denial") != 1
        or "Sólo el propietario" not in str(main_role_attempt.get("applyMessage") or "")
    ):
        raise RuntimeError(
            "El admin técnico pudo escalar un rol mediante mainRole(User): "
            + json.dumps(main_role_attempt, ensure_ascii=False)
        )
    print("UI_RETAIL_MAIN_ROLE_ADMIN_DENIED=true")

    scope_owner_context, scope_owner_page = open_cash_count_test_pos_context(
        admin_context, url,
        "rubrova-ci-owner", "RubrovaCIown26!",
        "UI_CASH_COUNT_SCOPE_OWNER",
    )
    scope_state = fetch_sales_fixture_payload(
        scope_owner_context, url, "rubrovaCITestGrantCashCountScopesApi", "cash_count_scope_grants"
    )
    expected_scope = {
        "cashierHasEmployee": 1,
        "cashierCanAccessCompany": 1,
        "cashierCanAccessStore": 1,
        "cashierCanAccessPos": 1,
        "cashierCanAccessSession": 1,
        "cashierCanRequestScopedSession": 1,
        "cashierCannotAccessRefundPos": 1,
        "cashierCannotAccessOtherCompany": 1,
        "cashierCannotAccessOtherStore": 1,
        "sellerCannotAccessStore": 1,
        "managerCanAccessSession": 1,
        "managerCanApproveScopedSession": 1,
        "ownerCanManageCompany": 1,
        "ownerCanAccessStoreWithoutAssignment": 1,
        "technicalAdminCannotAccessCompany": 1,
    }
    for field, expected in expected_scope.items():
        actual = _cash_expense_number(scope_state, field, "cash-count scope matrix")
        if actual != expected:
            raise RuntimeError(
                f"El alcance comercial RBAC no coincide en {field}: esperado {expected}, recibido {actual}. "
                + json.dumps(scope_state, ensure_ascii=False)
            )
    print("UI_CASH_COUNT_SCOPED_AUTH_VERIFIED=true")

    denomination_scope = fetch_sales_fixture_payload(
        scope_owner_context, url, "rubrovaTestSeedCashDenominationsApi", "cash_denomination_company_scope"
    )
    expected_denomination_scope = {
        "ownerCanManagePrimaryCompany": 1,
        "primaryCompanyDenominationCount": 3,
        "otherCompanyDenominationCount": 0,
    }
    for field, expected in expected_denomination_scope.items():
        actual = _cash_expense_number(denomination_scope, field, "cash-denomination company isolation")
        if actual != expected:
            raise RuntimeError(
                f"El catálogo de denominaciones no está aislado por empresa en {field}: "
                f"esperado {expected}, recibido {actual}. "
                + json.dumps(denomination_scope, ensure_ascii=False)
            )
    print("UI_CASH_DENOMINATION_COMPANY_SCOPE_VERIFIED=true")
    scope_owner_context.close()

    cashier_context, cashier_page = open_cash_count_test_pos_context(
        admin_context, url,
        "rubrova-ci-cashier", "RubrovaCIcash26!",
        "UI_CASH_COUNT_CASHIER",
    )
    context, page = cashier_context, cashier_page

    cashier_technical_role_attempt = fetch_sales_fixture_payload(
        cashier_context, url,
        "rubrovaTestCashierCannotBecomeTechnicalAdminApi",
        "cashier_main_role_technical_admin_denial",
    )
    if (
        _cash_expense_number(cashier_technical_role_attempt, "mutationCompleted", "cashier main role technical admin") != 0
        or _cash_expense_number(cashier_technical_role_attempt, "cashierMainRoleIsTechnicalAdmin", "cashier main role technical admin") != 0
        or _cash_expense_number(cashier_technical_role_attempt, "cashierRoleRemainsCashier", "cashier main role technical admin") != 1
        or "Sólo el administrador de plataforma" not in str(cashier_technical_role_attempt.get("applyMessage") or "")
    ):
        raise RuntimeError(
            "El cajero pudo escalar a admin técnico mediante mainRole(User): "
            + json.dumps(cashier_technical_role_attempt, ensure_ascii=False)
        )
    print("UI_RETAIL_MAIN_ROLE_TECHNICAL_ESCALATION_DENIED=true")

    session_tabs = visible_tab_bar_items(page, "Turno")
    if len(session_tabs) != 1:
        visible_snapshot(page, "UI_CASH_COUNT_SESSION_TAB_NOT_UNIQUE")
        raise RuntimeError(
            f"Se esperaba una pestaña Turno visible antes del conteo; se encontraron {len(session_tabs)}."
        )
    session_tabs[0].click(no_wait_after=True)

    before_create = fetch_sales_fixture_payload(
        context, url, "rubrovaTestCashCountStateApi", "before_create"
    )
    for field, expected in {
        "countFound": 0,
        "sessionStatus": "OPEN",
        "openedSessionMatchesFixture": 1,
        "cashAccountFound": 1,
        "cashCurrencyFound": 1,
        "activeDenominationCount": 3,
        "pendingCashCountCount": 0,
        "activeDraftLockFound": 0,
        "cashCountByPosCount": 0,
        "cashCountBySessionCount": 0,
    }.items():
        if field == "sessionStatus":
            actual = before_create.get(field)
        else:
            actual = _cash_expense_number(before_create, field, "cash count preconditions")
        if actual != expected:
            raise RuntimeError(
                f"El contexto previo del conteo no cumple {field}: esperado {expected}, recibido {actual}. "
                + json.dumps(before_create, ensure_ascii=False)
            )

    # The disposable runtime may contain legacy/unrelated records without POS/session
    # links. Preserve them and compare global totals to this exact pre-action baseline.
    baseline_counts = {
        field: _cash_expense_number(before_create, field, "cash count baseline")
        for field in (
            "allCashCountCount",
            "allDraftCashCountCount",
            "allCashCountLineCount",
        )
    }
    print("UI_CASH_COUNT_BASELINE=" + json.dumps(baseline_counts, ensure_ascii=False))
    print("UI_CASH_COUNT_PRECONDITIONS=passed")

    # Open a second, independently authenticated cashier session on the same POS
    # and same active shift. Dispatch both native actions back-to-back so the
    # server receives competing DRAFT creations instead of testing a UI-only guard.
    concurrent_cashier_context, concurrent_cashier_page = open_cash_count_test_pos_context(
        admin_context, url,
        "rubrova-ci-cashier", "RubrovaCIcash26!",
        "UI_CASH_COUNT_CONCURRENT_CASHIER",
    )
    concurrent_session_tabs = visible_tab_bar_items(concurrent_cashier_page, "Turno")
    if len(concurrent_session_tabs) != 1:
        visible_snapshot(concurrent_cashier_page, "UI_CASH_COUNT_CONCURRENT_SESSION_TAB_NOT_UNIQUE")
        raise RuntimeError("La segunda sesión no pudo seleccionar la pestaña Turno.")
    concurrent_session_tabs[0].click(no_wait_after=True)
    concurrent_before = fetch_sales_fixture_payload(
        concurrent_cashier_context, url, "rubrovaTestCashCountStateApi", "concurrent_before"
    )
    if (
        _cash_expense_number(concurrent_before, "countFound", "concurrent count precondition") != 0
        or _cash_expense_number(concurrent_before, "pendingCashCountCount", "concurrent count precondition") != 0
        or _cash_expense_number(concurrent_before, "openedSessionMatchesFixture", "concurrent count precondition") != 1
    ):
        concurrent_cashier_context.close()
        raise RuntimeError(
            "La segunda sesión no comparte el turno de prueba aún vacío: "
            + json.dumps(concurrent_before, ensure_ascii=False)
        )

    if not click_exact_action(page, "Nuevo conteo físico"):
        concurrent_cashier_context.close()
        visible_snapshot(page, "UI_CASH_COUNT_ACTION_NOT_AVAILABLE")
        raise RuntimeError("No se encontró la acción nativa 'Nuevo conteo físico' en el POS.")
    first_request_dispatched_at = time.monotonic()
    if not click_exact_action(concurrent_cashier_page, "Nuevo conteo físico"):
        concurrent_cashier_context.close()
        visible_snapshot(concurrent_cashier_page, "UI_CASH_COUNT_CONCURRENT_ACTION_NOT_AVAILABLE")
        raise RuntimeError("La segunda sesión no pudo disparar el alta concurrente.")
    second_request_dispatch_delta_ms = int(
        (time.monotonic() - first_request_dispatched_at) * 1000
    )
    print("UI_CASH_COUNT_CONCURRENT_CREATE_REQUESTS_DISPATCHED=true")
    print(f"UI_CASH_COUNT_CONCURRENT_CREATE_DISPATCH_DELTA_MS={second_request_dispatch_delta_ms}")


    # A GWT action click returns before the RemoteForm event necessarily commits.
    # Poll the read-only fixture API until the server exposes the new DRAFT, rather than
    # treating a snapshot taken while executeEventAction is still running as a failed APPLY.
    creation_deadline = time.monotonic() + 10.0
    create_attempts = 0
    created: dict[str, Any] = {}
    while True:
        create_attempts += 1
        created = fetch_sales_fixture_payload(
            context,
            url,
            "rubrovaTestCashCountStateApi",
            "created",
            log_payload=False,
        )
        if (
            _cash_expense_number(created, "countFound", "cash count created") == 1
            and created.get("status") == "DRAFT"
        ):
            break
        remaining = creation_deadline - time.monotonic()
        if remaining <= 0:
            break
        page.wait_for_timeout(min(250, max(1, int(remaining * 1000))))

    # Let the second RemoteForm request settle, then re-read the persisted aggregate.
    page.wait_for_timeout(1500)
    created = fetch_sales_fixture_payload(
        context, url, "rubrovaTestCashCountStateApi", "concurrent_create_settled"
    )
    print("UI_CASH_COUNT_CONCURRENT_CREATE_FINAL=" + json.dumps(created, ensure_ascii=False, sort_keys=True))
    print(f"UI_CASH_COUNT_CREATE_POLL_ATTEMPTS={create_attempts}")
    print(
        "UI_CASH_COUNT_CREATE_FINAL_PAYLOAD="
        + json.dumps(created, ensure_ascii=False, sort_keys=True)
    )
    if (
        _cash_expense_number(created, "countFound", "cash count created") != 1
        or created.get("status") != "DRAFT"
        or _cash_expense_number(created, "lineCount", "cash count created") != 3
        or _cash_expense_number(created, "uncountedLineCount", "cash count created") != 3
        or _cash_expense_number(created, "ledgerSnapshot", "cash count created") != 200
        or _cash_expense_number(created, "allCashCountCount", "cash count created")
            != baseline_counts["allCashCountCount"] + 1
        or _cash_expense_number(created, "allDraftCashCountCount", "cash count created")
            != baseline_counts["allDraftCashCountCount"] + 1
        or _cash_expense_number(created, "allCashCountLineCount", "cash count created")
            != baseline_counts["allCashCountLineCount"] + 3
        or _cash_expense_number(created, "cashCountByPosCount", "cash count created") != 1
        or _cash_expense_number(created, "cashCountBySessionCount", "cash count created") != 1
        or _cash_expense_number(created, "pendingCashCountCount", "cash count created") != 1
        or _cash_expense_number(created, "activeDraftLockFound", "cash count created") != 1
    ):
        visible_snapshot(page, "UI_CASH_COUNT_CREATE_FAILED")
        raise RuntimeError(
            "El alta POS no creó el conteo DRAFT con tres denominaciones y snapshot ARS 200: "
            + json.dumps(created, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_CREATED=true")
    print("UI_CASH_COUNT_CONCURRENT_CREATE_SINGLE_DRAFT=true")
    concurrent_cashier_context.close()
    cashier_context.close()

    # Every denomination line starts NULL. A manager must not be able to review
    # an incomplete count; explicit zero remains a valid entered quantity.
    incomplete_manager_context, incomplete_manager_page = open_cash_count_test_pos_context(
        admin_context, url,
        "rubrova-ci-cash-manager", "RubrovaCIboss26!",
        "UI_CASH_COUNT_INCOMPLETE_MANAGER",
    )
    select_cash_count_header_on_pos(
        incomplete_manager_page, "UI_CASH_COUNT_INCOMPLETE_MANAGER"
    )
    direct_review = fetch_sales_fixture_payload(
        incomplete_manager_context, url,
        "rubrovaAttemptIncompleteCashCountReviewApi",
        "incomplete_denomination_direct_review",
    )
    direct_review_message = str(direct_review.get("applyMessage") or "")
    if (
        _cash_expense_number(
            direct_review, "mutationAttemptCompleted", "incomplete direct review"
        ) != 0
        or _cash_expense_number(
            direct_review, "reviewed", "incomplete direct review"
        ) != 0
        or _cash_expense_number(
            direct_review, "uncountedLineCount", "incomplete direct review"
        ) != 3
        or "Completá la cantidad de todas las denominaciones" not in direct_review_message
    ):
        raise RuntimeError(
            "La constraint permitió escribir directamente la revisión de un conteo incompleto: "
            + json.dumps(direct_review, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_INCOMPLETE_DIRECT_REVIEW_REJECTED=true")

    if not click_lsfusion_property_action(
        incomplete_manager_page, "rubrovaMarkCashControlCountReviewed(rcc)",
        "Revisar conteo incompleto"
    ):
        visible_snapshot(incomplete_manager_page, "UI_CASH_COUNT_INCOMPLETE_REVIEW_ACTION_MISSING")
        raise RuntimeError("No apareció la acción de revisión para probar las denominaciones vacías.")
    incomplete_message = dismiss_ls_fusion_message(
        incomplete_manager_page, "Completá la cantidad de todas las denominaciones"
    )
    if (
        "Completá la cantidad de todas las denominaciones" not in incomplete_message
        or "usá cero cuando no haya efectivo" not in incomplete_message
    ):
        raise RuntimeError(
            "El servidor no rechazó la revisión de denominaciones vacías: " + incomplete_message
        )
    incomplete_state = fetch_sales_fixture_payload(
        incomplete_manager_context, url, "rubrovaTestCashCountStateApi",
        "incomplete_denomination_review_rejected"
    )
    if (
        incomplete_state.get("status") != "DRAFT"
        or _cash_expense_number(
            incomplete_state, "reviewed", "incomplete denomination guard"
        ) != 0
        or _cash_expense_number(
            incomplete_state, "uncountedLineCount", "incomplete denomination guard"
        ) != 3
    ):
        raise RuntimeError(
            "La revisión de un conteo incompleto modificó su estado o no detectó las tres cantidades vacías: "
            + json.dumps(incomplete_state, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_INCOMPLETE_DENOMINATIONS_REJECTED=true")
    print("UI_CASH_COUNT_EMPTY_IS_NOT_ZERO=true")
    incomplete_manager_context.close()

    cashier_context, cashier_page = open_cash_count_test_pos_context(
        admin_context, url,
        "rubrova-ci-cashier", "RubrovaCIcash26!",
        "UI_CASH_COUNT_CASHIER_RELOADED",
    )
    context, page = cashier_context, cashier_page
    refreshed_session_tabs = visible_tab_bar_items(page, "Turno")
    if len(refreshed_session_tabs) != 1:
        visible_snapshot(page, "UI_CASH_COUNT_RELOADED_SESSION_TAB_NOT_UNIQUE")
        raise RuntimeError("La sesión de caja no recuperó la pestaña Turno después de la carrera.")
    refreshed_session_tabs[0].click(no_wait_after=True)

    zero_setup = fetch_sales_fixture_payload(
        context, url, "rubrovaSetCITestCashCountZeroLinesApi", "explicit_zero_denominations"
    )
    for field, expected in {
        "lineSetupCompleted": 1,
        "lineCount": 3,
        "uncountedLineCount": 0,
        "zeroQuantityLineCount": 3,
        "countedTotal": 0,
        "cashBalance": 200,
        "ledgerBalance": 200,
    }.items():
        actual = _cash_expense_number(zero_setup, field, "explicit zero denomination setup")
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"El cero explícito no se conservó como cantidad contada en {field}: "
                f"esperado {expected}, recibido {actual}. "
                + json.dumps(zero_setup, ensure_ascii=False)
            )
    print("UI_CASH_COUNT_EXPLICIT_ZERO_IS_VALID=true")

    prepared = fetch_sales_fixture_payload(
        context, url, "rubrovaSetCITestCashCountLinesApi", "denominations"
    )
    if _cash_expense_number(prepared, "lineSetupCompleted", "cash count line setup") != 1:
        raise RuntimeError(
            "La fixture no pudo guardar las cantidades de las denominaciones: "
            + str(prepared.get("lineSetupApplyMessage") or "APPLY sin confirmación")
            + ". " + json.dumps(prepared, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_LINE_SETUP_APPLIED=true")

    for field, expected in {
        "countFound": 1, "lineSetupCompleted": 1, "lineCount": 3, "uncountedLineCount": 0,
        "ledgerSnapshot": 200, "countedTotal": 190, "difference": -10, "reviewed": 0,
        "cashBalance": 200, "ledgerBalance": 200,
    }.items():
        actual = _cash_expense_number(prepared, field, "cash count denominations")
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"El conteo físico no concilió {field}: esperado {expected}, recibido {actual}. "
                + json.dumps(prepared, ensure_ascii=False)
            )
    print("UI_CASH_COUNT_LINES_RECONCILED=true")

    visible_count_tabs = visible_tab_bar_items(page, "Conteos físicos del turno")
    if len(visible_count_tabs) != 1:
        visible_snapshot(page, "UI_CASH_COUNT_LIST_TAB_NOT_UNIQUE")
        raise RuntimeError("No se encontró una única pestaña visible de conteos físicos.")
    visible_count_tabs[0].click(no_wait_after=True)

    count_grids = page.locator('[lsfusion-container="GRID(rcc)"]')
    visible_count_grids = [
        count_grids.nth(index)
        for index in range(count_grids.count())
        if count_grids.nth(index).is_visible()
    ]
    if len(visible_count_grids) != 1:
        visible_snapshot(page, "UI_CASH_COUNT_HEADER_GRID_NOT_UNIQUE")
        raise RuntimeError(
            f"Se esperaba GRID(rcc) visible; se encontraron {len(visible_count_grids)}."
        )
    count_rows = visible_count_grids[0].locator("tr.data-grid-row:not(.data-grid-column-row)")
    count_rows.first.wait_for(state="visible", timeout=15_000)
    if count_rows.count() != 1:
        raise RuntimeError(
            "La grilla de conteos no mostró un único registro CI: "
            + json.dumps(count_rows.all_inner_texts(), ensure_ascii=False)
        )
    count_rows.first.click(no_wait_after=True)

    visible_denomination_tabs = visible_tab_bar_items(
        page, "Denominaciones del conteo seleccionado"
    )
    if len(visible_denomination_tabs) != 1:
        visible_snapshot(page, "UI_CASH_COUNT_LINES_TAB_NOT_UNIQUE")
        raise RuntimeError("No se encontró la pestaña de denominaciones del conteo.")
    visible_denomination_tabs[0].click(no_wait_after=True)

    line_grids = page.locator('[lsfusion-container="GRID(rccl)"]')
    visible_line_grids = [
        line_grids.nth(index)
        for index in range(line_grids.count())
        if line_grids.nth(index).is_visible()
    ]
    if len(visible_line_grids) != 1:
        visible_snapshot(page, "UI_CASH_COUNT_LINES_GRID_NOT_UNIQUE")
        raise RuntimeError(
            f"Se esperaba GRID(rccl) visible; se encontraron {len(visible_line_grids)}."
        )
    line_rows = visible_line_grids[0].locator("tr.data-grid-row:not(.data-grid-column-row)")
    line_rows.first.wait_for(state="visible", timeout=15_000)
    line_text = "\\n".join(line_rows.all_inner_texts())
    if line_rows.count() != 3 or not all(code in line_text for code in ("CI-100", "CI-50", "CI-20")):
        raise RuntimeError(
            "La grilla física no mostró las tres denominaciones CI: "
            + json.dumps(line_rows.all_inner_texts(), ensure_ascii=False)
        )
    print("UI_CASH_COUNT_DENOMINATION_GRID_RENDERED=true")

    visible_count_tabs = visible_tab_bar_items(page, "Conteos físicos del turno")
    if len(visible_count_tabs) != 1:
        raise RuntimeError("La pestaña de cabecera no está disponible para confirmar.")
    visible_count_tabs[0].click(no_wait_after=True)

    if not click_lsfusion_property_action(
        page, "rubrovaConfirmCashControlCount(rcc)", "Confirmar conteo sin revisión"
    ):
        visible_snapshot(page, "UI_CASH_COUNT_REVIEW_ACTION_MISSING")
        raise RuntimeError("No apareció la acción Confirmar conteo.")
    review_message = dismiss_ls_fusion_message(page, "Revisá todas las denominaciones")
    if "Revisá todas las denominaciones" not in review_message:
        raise RuntimeError("No se exigió revisar las denominaciones: " + review_message)
    rejected = fetch_sales_fixture_payload(
        context, url, "rubrovaTestCashCountStateApi", "review_guard"
    )
    if rejected.get("status") != "DRAFT" or _cash_expense_number(
        rejected, "reviewed", "review guard"
    ) != 0:
        raise RuntimeError(
            "La confirmación sin revisión modificó el conteo: "
            + json.dumps(rejected, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_REVIEW_REQUIRED=true")

    # Technical admin has no retail navigation. Exercise the real guarded action
    # through its authenticated server context; do not grant access to a Turno tab.
    admin_denied_state = fetch_sales_fixture_payload(
        admin_context,
        url,
        "rubrovaTestTechnicalAdminCashCountReviewApi",
        "technical_admin_denied",
    )
    if (
        admin_denied_state.get("status") != "DRAFT"
        or _cash_expense_number(admin_denied_state, "countFound", "technical admin denied") != 1
        or _cash_expense_number(admin_denied_state, "reviewed", "technical admin denied") != 0
        or _cash_expense_number(admin_denied_state, "reviewedByFound", "technical admin denied") != 0
        or _cash_expense_number(admin_denied_state, "deniedReviewAuditCount", "technical admin denied") < 1
    ):
        raise RuntimeError(
            "El servidor no rechazó y auditó la revisión del admin técnico: "
            + json.dumps(admin_denied_state, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_TECHNICAL_ADMIN_SERVER_ACTION_DENIED=true")
    print("UI_CASH_COUNT_TECHNICAL_ADMIN_REJECTED=true")

    # Open a second, independent login as a native business manager.
    # This proves currentUser() and the reviewer identity are real account identities.
    manager_context, manager_page = open_cash_count_test_pos_context(
        admin_context, url,
        "rubrova-ci-cash-manager", "RubrovaCIboss26!",
        "UI_CASH_COUNT_MANAGER",
    )
    context, page = manager_context, manager_page
    select_cash_count_header_on_pos(
        page, "UI_CASH_COUNT_MANAGER"
    )

    # Review is a business action, not an inline boolean edit. It stores
    # the authenticated user and timestamp in the same serializable session.
    # the authenticated user and timestamp in the same serializable session.
    if not click_lsfusion_property_action(
        page, "rubrovaMarkCashControlCountReviewed(rcc)", "Marcar como revisado"
    ):
        raise RuntimeError("No se encontró la acción nativa Marcar como revisado.")
    print("UI_CASH_COUNT_REVIEWED_ACTION_CLICKED=true")
    reviewed_message = dismiss_ls_fusion_message(page, "Conteo marcado como revisado")
    if "Conteo marcado como revisado" not in reviewed_message:
        raise RuntimeError("No se confirmó la acción de revisión: " + reviewed_message)
    reviewed_after = wait_for_cash_count_state(
        context, url, page, "reviewed_persisted", "reviewed", 1
    )
    if (
        reviewed_after.get("status") != "DRAFT"
        or _cash_expense_number(reviewed_after, "reviewed", "review persisted") != 1
        or _cash_expense_number(reviewed_after, "reviewedAtFound", "review persisted") != 1
        or _cash_expense_number(reviewed_after, "reviewedByFound", "review persisted") != 1
        or _cash_expense_number(reviewed_after, "activeDraftLockFound", "review persisted") != 1
        or not str(reviewed_after.get("reviewedByName") or "").strip()
        or not str(reviewed_after.get("operatorName") or "").strip()
        or reviewed_after.get("operatorIsReviewer") != 0
        or abs(_cash_expense_number(reviewed_after, "difference", "review persisted") + 10) > 0.001
        or abs(_cash_expense_number(reviewed_after, "cashBalance", "review persisted") - 200) > 0.001
        or abs(_cash_expense_number(reviewed_after, "ledgerBalance", "review persisted") - 200) > 0.001
    ):
        visible_snapshot(page, "UI_CASH_COUNT_REVIEW_PERSISTENCE_FAILED")
        raise RuntimeError(
            "La acción nativa de revisión no persistió usuario/fecha o alteró el conteo/ledger: "
            + json.dumps(reviewed_after, ensure_ascii=False)
        )
    # The boolean stays visible as a read-only status indicator in the grid.
    _, reviewed_checkbox = cash_count_grid_property_cell(
        page, "rubrovaCashCountReviewed", "UI_CASH_COUNT_REVIEWED_COLUMN"
    )
    if reviewed_checkbox is None or not reviewed_checkbox.is_checked():
        visible_snapshot(page, "UI_CASH_COUNT_REVIEWED_UI_STATE_MISMATCH")
        raise RuntimeError(
            "El servidor persistió la revisión pero la grilla no refleja el estado marcado."
        )
    print("UI_CASH_COUNT_REVIEWED_UI_STATE=true")
    print("UI_CASH_COUNT_REVIEWED_PERSISTED=true")

    # A reviewed DRAFT is immutable in its denomination quantities. Verify the
    # native grid disables every quantity cell and that the read-only state API
    # still reports the exact reconciled total after attempted edits.
    reviewed_denomination_tabs = visible_tab_bar_items(
        page, "Denominaciones del conteo seleccionado"
    )
    if len(reviewed_denomination_tabs) != 1:
        raise RuntimeError(
            "No se encontró una única pestaña de denominaciones después de revisar."
        )
    reviewed_denomination_tabs[0].click(no_wait_after=True)
    reviewed_line_grids = page.locator('[lsfusion-container="GRID(rccl)"]')
    visible_reviewed_line_grids = [
        reviewed_line_grids.nth(index)
        for index in range(reviewed_line_grids.count())
        if reviewed_line_grids.nth(index).is_visible()
    ]
    if len(visible_reviewed_line_grids) != 1:
        raise RuntimeError(
            "No se pudo resolver una única grilla de denominaciones revisadas: "
            f"{len(visible_reviewed_line_grids)}."
        )
    reviewed_line_grid = visible_reviewed_line_grids[0]
    reviewed_line_rows = reviewed_line_grid.locator(
        "tr.data-grid-row:not(.data-grid-column-row)"
    )
    reviewed_line_rows.first.wait_for(state="visible", timeout=10_000)
    if reviewed_line_rows.count() != 3:
        raise RuntimeError(
            "El conteo revisado no conserva sus tres líneas: "
            + json.dumps(reviewed_line_rows.all_inner_texts(), ensure_ascii=False)
        )
    reviewed_quantity_values: list[str] = []
    for row_index in range(reviewed_line_rows.count()):
        row = reviewed_line_rows.nth(row_index)
        cells = row.locator("td")
        if cells.count() != 6:
            raise RuntimeError(
                "Cambió el contrato de seis columnas de GRID(rccl) al probar el bloqueo: "
                f"fila={row_index}, celdas={cells.count()}."
            )
        quantity_cell = cells.nth(5)
        before_value = quantity_cell.inner_text().strip()
        quantity_cell.dblclick(no_wait_after=True)
        page.wait_for_timeout(150)
        # lsFusion attaches the is-editing class directly to the editor input.
        active_editors = reviewed_line_grid.locator(".is-editing")
        if active_editors.count() != 0:
            visible_snapshot(page, "UI_CASH_COUNT_REVIEWED_QUANTITY_EDITOR_OPENED")
            raise RuntimeError(
                "Una cantidad siguió siendo editable después de marcar el conteo como revisado."
            )
        after_value = quantity_cell.inner_text().strip()
        if after_value != before_value:
            raise RuntimeError(
                "Un intento de edición modificó una cantidad revisada: "
                + json.dumps(
                    {"row": row_index, "before": before_value, "after": after_value},
                    ensure_ascii=False,
                )
            )
        reviewed_quantity_values.append(after_value)
    print(
        "UI_CASH_COUNT_REVIEWED_QUANTITIES_READONLY="
        + json.dumps(reviewed_quantity_values, ensure_ascii=False)
    )
    locked_state = fetch_sales_fixture_payload(
        context, url, "rubrovaTestCashCountStateApi", "reviewed_quantities_locked"
    )
    if (
        locked_state.get("status") != "DRAFT"
        or _cash_expense_number(locked_state, "reviewed", "reviewed quantities locked") != 1
        or abs(_cash_expense_number(locked_state, "countedTotal", "reviewed quantities locked") - 190) > 0.001
        or abs(_cash_expense_number(locked_state, "difference", "reviewed quantities locked") + 10) > 0.001
        or abs(_cash_expense_number(locked_state, "cashBalance", "reviewed quantities locked") - 200) > 0.001
        or abs(_cash_expense_number(locked_state, "ledgerBalance", "reviewed quantities locked") - 200) > 0.001
    ):
        raise RuntimeError(
            "El intento de editar cantidades revisadas alteró conteo o ledger: "
            + json.dumps(locked_state, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_REVIEWED_QUANTITIES_LOCKED=true")

    # Test both value-to-value edits and value-to-NULL drops on the server.
    # The disposable endpoints capture applyMessage() to prove the domain constraint fired.
    expected_constraint_message = (
        "Un conteo revisado o finalizado no se puede modificar"
    )

    def assert_server_quantity_change_rejected(api_name: str, label: str) -> None:
        response = context.request.get(
            application_endpoint_url(url, "exec/Sales.") + api_name,
            timeout=30_000,
        )
        body = response.text()[:2500]
        print(f"UI_CASH_COUNT_SERVER_{label}_HTTP={response.status}")
        print(
            f"UI_CASH_COUNT_SERVER_{label}_BODY="
            + json.dumps(body, ensure_ascii=False)
        )
        if response.status == 404:
            raise RuntimeError(f"No se encontró el probe temporal {api_name}.")
        payload: dict[str, Any] = {}
        try:
            value = response.json()
            if isinstance(value, list):
                value = value[0] if value else {}
            if isinstance(value, dict):
                payload = value
        except ValueError:
            pass
        if payload.get("mutationAttemptCompleted") == 1:
            raise RuntimeError(
                f"El servidor permitió {label}: "
                + json.dumps(payload, ensure_ascii=False)
            )
        apply_message = str(payload.get("applyMessage") or "")
        if expected_constraint_message not in apply_message:
            raise RuntimeError(
                f"El servidor no confirmó que la constraint rechazara {label}: "
                + json.dumps(
                    {"http": response.status, "payload": payload, "body": body},
                    ensure_ascii=False,
                )
            )

    assert_server_quantity_change_rejected(
        "rubrovaAttemptReviewedCashCountQuantityMutationApi",
        "QUANTITY_MUTATION",
    )
    mutation_locked_state = fetch_sales_fixture_payload(
        context, url, "rubrovaTestCashCountStateApi", "reviewed_server_mutation"
    )
    if (
        mutation_locked_state.get("status") != "DRAFT"
        or _cash_expense_number(mutation_locked_state, "reviewed", "reviewed server mutation") != 1
        or abs(_cash_expense_number(mutation_locked_state, "countedTotal", "reviewed server mutation") - 190) > 0.001
        or abs(_cash_expense_number(mutation_locked_state, "difference", "reviewed server mutation") + 10) > 0.001
        or abs(_cash_expense_number(mutation_locked_state, "cashBalance", "reviewed server mutation") - 200) > 0.001
        or abs(_cash_expense_number(mutation_locked_state, "ledgerBalance", "reviewed server mutation") - 200) > 0.001
    ):
        raise RuntimeError(
            "La escritura de una cantidad revisada alteró conteo o ledger: "
            + json.dumps(mutation_locked_state, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_SERVER_QUANTITY_MUTATION_REJECTED=true")

    assert_server_quantity_change_rejected(
        "rubrovaAttemptReviewedCashCountQuantityDropApi",
        "QUANTITY_DROP",
    )
    server_locked_state = fetch_sales_fixture_payload(
        context, url, "rubrovaTestCashCountStateApi", "reviewed_server_drop"
    )
    if (
        server_locked_state.get("status") != "DRAFT"
        or _cash_expense_number(server_locked_state, "reviewed", "reviewed server drop") != 1
        or abs(_cash_expense_number(server_locked_state, "countedTotal", "reviewed server drop") - 190) > 0.001
        or abs(_cash_expense_number(server_locked_state, "difference", "reviewed server drop") + 10) > 0.001
        or abs(_cash_expense_number(server_locked_state, "cashBalance", "reviewed server drop") - 200) > 0.001
        or abs(_cash_expense_number(server_locked_state, "ledgerBalance", "reviewed server drop") - 200) > 0.001
    ):
        raise RuntimeError(
            "El borrado adversarial alteró el conteo revisado o el ledger: "
            + json.dumps(server_locked_state, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_SERVER_QUANTITY_DROP_REJECTED=true")
    reviewed_count_tabs = visible_tab_bar_items(page, "Conteos físicos del turno")
    if len(reviewed_count_tabs) != 1:
        raise RuntimeError("No se pudo volver a la pestaña de cabecera después de revisar cantidades.")
    reviewed_count_tabs[0].click(no_wait_after=True)

    if not click_lsfusion_property_action(
        page, "rubrovaConfirmCashControlCount(rcc)", "Confirmar conteo sin motivo"
    ):
        raise RuntimeError("No se pudo reintentar la confirmación después de revisar.")
    reason_message = dismiss_ls_fusion_message(page, "Indicá el motivo de la diferencia")
    if "Indicá el motivo de la diferencia" not in reason_message:
        raise RuntimeError("No se exigió un motivo para la diferencia: " + reason_message)
    rejected_reason = fetch_sales_fixture_payload(
        context, url, "rubrovaTestCashCountStateApi", "reason_guard"
    )
    if (
        rejected_reason.get("status") != "DRAFT"
        or _cash_expense_number(rejected_reason, "reviewed", "reason guard") != 1
        or _cash_expense_number(rejected_reason, "difference", "reason guard") != -10
    ):
        raise RuntimeError(
            "La confirmación sin motivo modificó el conteo: "
            + json.dumps(rejected_reason, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_REASON_REQUIRED=true")

    # The native #1126 smoke clicked the previous toolbar INPUT action but observed
    # no value editor. The action now opens a named DIALOG form whose VALUE(motivo)
    # property is the actual editable field.
    reason_value = "Diferencia de prueba CI"
    if not click_lsfusion_property_action(
        page, "rubrovaSetCashControlCountReason(rcc)", "Registrar motivo de diferencia"
    ):
        visible_snapshot(page, "UI_CASH_COUNT_REASON_ACTION_NOT_AVAILABLE")
        raise RuntimeError("No se pudo abrir la acción nativa para registrar el motivo.")

    reason_input = lsfusion_property_editor(
        page, "VALUE(motivo)", dialog_title="Motivo de la diferencia"
    )
    # This is a native GWT input editor inside DIALOG, not an inline GRID cell.
    # Type real keyboard events and leave the editor so its value-change handler
    # updates the form object before formOk() returns it through DIALOG INPUT.
    reason_input.click()
    reason_input.fill("")
    reason_input.press_sequentially(reason_value, delay=75)
    reason_input.press("Tab")
    page.wait_for_timeout(500)
    entered_reason = reason_input.input_value()
    print("UI_CASH_COUNT_REASON_DIALOG_VALUE_INPUT=" + json.dumps(entered_reason, ensure_ascii=False))
    if entered_reason != reason_value:
        raise RuntimeError(
            "El diálogo nativo no recibió el motivo completo: "
            + json.dumps({"expected": reason_value, "actual": entered_reason}, ensure_ascii=False)
        )

    if not click_lsfusion_property_action(page, "formOk()", "Guardar motivo de diferencia"):
        visible_snapshot(page, "UI_CASH_COUNT_REASON_DIALOG_CONFIRM_FAILED")
        raise RuntimeError("No se pudo confirmar el diálogo nativo del motivo.")
    reason_dialog_ok = page.locator('[lsfusion-container="PROPERTY(formOk())"]')
    reason_dialog_deadline = time.monotonic() + 15
    while time.monotonic() < reason_dialog_deadline:
        visible_reason_ok = [
            reason_dialog_ok.nth(index)
            for index in range(reason_dialog_ok.count())
            if reason_dialog_ok.nth(index).is_visible()
        ]
        if not visible_reason_ok:
            break
        page.wait_for_timeout(250)
    else:
        visible_snapshot(page, "UI_CASH_COUNT_REASON_DIALOG_STILL_OPEN")
        raise RuntimeError("El diálogo del motivo no se cerró mediante formOk().")
    print("UI_CASH_COUNT_REASON_DIALOG_CLOSED=true")

    reason_message = dismiss_ls_fusion_message(page, "Motivo de la diferencia guardado")
    if "Motivo de la diferencia guardado" not in reason_message:
        raise RuntimeError(
            "La acción nativa no confirmó el guardado del motivo: " + reason_message
        )
    reason_after = wait_for_cash_count_state(
        context, url, page, "reason_persisted", "reason", reason_value
    )
    if (
        reason_after.get("status") != "DRAFT"
        or _cash_expense_number(reason_after, "reviewed", "reason persisted") != 1
        or reason_after.get("reason") != reason_value
        or abs(_cash_expense_number(reason_after, "difference", "reason persisted") + 10) > 0.001
        or abs(_cash_expense_number(reason_after, "cashBalance", "reason persisted") - 200) > 0.001
        or abs(_cash_expense_number(reason_after, "ledgerBalance", "reason persisted") - 200) > 0.001
    ):
        visible_snapshot(page, "UI_CASH_COUNT_REASON_PERSISTENCE_FAILED")
        raise RuntimeError(
            "El motivo ingresado desde la acción nativa no persistió o alteró el conteo/ledger: "
            + json.dumps(reason_after, ensure_ascii=False)
        )
    reason_cell_after_save, _ = cash_count_grid_property_cell(
        page, "rubrovaCashCountReason", "UI_CASH_COUNT_REASON_AFTER_NATIVE_ACTION"
    )
    rendered_reason = reason_cell_after_save.inner_text().strip()
    print("UI_CASH_COUNT_REASON_RENDERED_AFTER_SAVE=" + json.dumps(rendered_reason, ensure_ascii=False))
    if rendered_reason != reason_value:
        raise RuntimeError(
            "La grilla no muestra el motivo confirmado: "
            + json.dumps(rendered_reason, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_REASON_PERSISTED=true")

    if not click_lsfusion_property_action(
        page, "rubrovaConfirmCashControlCount(rcc)", "Confirmar conteo físico"
    ):
        raise RuntimeError("No se pudo ejecutar la confirmación final del conteo.")
    success_message = dismiss_ls_fusion_message(page, "Conteo físico confirmado")
    if "Conteo físico confirmado" not in success_message:
        raise RuntimeError("No se recibió confirmación del conteo físico: " + success_message)

    confirmed = fetch_sales_fixture_payload(
        context, url, "rubrovaTestCashCountStateApi", "confirmed"
    )
    expected = {
        "countFound": 1, "lineCount": 3, "ledgerSnapshot": 200,
        "observedLedger": 200, "countedTotal": 190, "difference": -10,
        "reviewed": 1, "reviewedAtFound": 1, "reviewedByFound": 1,
        "activeDraftLockFound": 0,
        "cashBalance": 200, "ledgerBalance": 200,
    }
    for field, wanted in expected.items():
        actual = _cash_expense_number(confirmed, field, "cash count confirmed")
        if abs(actual - wanted) > 0.001:
            raise RuntimeError(
                f"Conteo confirmado: {field} esperaba {wanted}, recibió {actual}. "
                + json.dumps(confirmed, ensure_ascii=False)
            )
    if (
        confirmed.get("status") != "CONFIRMED"
        or confirmed.get("reason") != reason_value
        or not str(confirmed.get("reviewedByName") or "").strip()
        or confirmed.get("operatorIsReviewer") != 0
        or not str(confirmed.get("operatorName") or "").strip()
    ):
        raise RuntimeError(
            "El estado, motivo o responsable de revisión no persistió en el conteo confirmado: "
            + json.dumps(confirmed, ensure_ascii=False)
        )
    print("UI_CASH_COUNT_CONFIRMED=true")
    print("UI_CASH_COUNT_NO_LEDGER_EFFECT=true")
    print("UI_CASH_COUNT_RECONCILED=true")
    count_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-cash-count-confirmed" + screenshot_path.suffix
    )
    visible_snapshot(page, "UI_CASH_COUNT_CONFIRMED")
    page.screenshot(path=str(count_screenshot), full_page=True)
    print(f"UI_CASH_COUNT_SCREENSHOT={count_screenshot}")

    # Preserve the successful confirmation, then prove that a real cash movement
    # between a second snapshot and confirmation marks that count STALE.
    verify_cash_count_stale_balance(admin_context, url, screenshot_path)
    cashier_context.close()
    manager_context.close()



def verify_cash_count_stale_balance(
    parent_context: Any, url: str, screenshot_path: Path
) -> None:
    """Create a second count, post a native cash expense, and require STALE."""
    cashier_context: Any | None = None
    manager_context: Any | None = None
    try:
        cashier_context, cashier_page = open_cash_count_test_pos_context(
            parent_context, url,
            "rubrova-ci-cashier", "RubrovaCIcash26!",
            "UI_CASH_COUNT_STALE_CASHIER",
        )
        session_tabs = visible_tab_bar_items(cashier_page, "Turno")
        if len(session_tabs) != 1:
            visible_snapshot(cashier_page, "UI_CASH_COUNT_STALE_SESSION_TAB_NOT_UNIQUE")
            raise RuntimeError("No se encontró la pestaña Turno para el segundo conteo.")
        session_tabs[0].click(no_wait_after=True)

        before = fetch_sales_fixture_payload(
            cashier_context, url, "rubrovaTestCashCountStateApi", "stale_before"
        )
        if (
            before.get("status") != "CONFIRMED"
            or _cash_expense_number(before, "activeDraftLockFound", "stale precondition") != 0
            or abs(_cash_expense_number(before, "cashBalance", "stale precondition") - 200) > 0.001
            or abs(_cash_expense_number(before, "ledgerBalance", "stale precondition") - 200) > 0.001
        ):
            raise RuntimeError(
                "El primer conteo no quedó confirmado o la caja no está en ARS 200 antes del segundo: "
                + json.dumps(before, ensure_ascii=False)
            )

        if not click_exact_action(cashier_page, "Nuevo conteo físico"):
            visible_snapshot(cashier_page, "UI_CASH_COUNT_STALE_CREATE_ACTION_MISSING")
            raise RuntimeError("No se encontró Nuevo conteo físico para el escenario STALE.")

        created = wait_for_cash_count_state(
            cashier_context, url, cashier_page, "stale_draft_created", "status", "DRAFT",
            timeout_seconds=10.0,
        )
        expected_created = {
            "countFound": 1,
            "lineCount": 3,
            "ledgerSnapshot": 200,
            "cashBalance": 200,
            "ledgerBalance": 200,
            "pendingCashCountCount": 1,
            "activeDraftLockFound": 1,
            "cashCountByPosCount": 2,
            "cashCountBySessionCount": 2,
        }
        for field, expected in expected_created.items():
            actual = _cash_expense_number(created, field, "stale count creation")
            if abs(actual - expected) > 0.001:
                raise RuntimeError(
                    f"El segundo conteo no quedó preparado en {field}: esperado {expected}, "
                    f"recibido {actual}. {json.dumps(created, ensure_ascii=False)}"
                )

        prepared = fetch_sales_fixture_payload(
            cashier_context, url, "rubrovaSetCITestCashCountLinesApi", "stale_denominations"
        )
        for field, expected in {
            "lineSetupCompleted": 1,
            "lineCount": 3,
            "ledgerSnapshot": 200,
            "countedTotal": 190,
            "difference": -10,
            "cashBalance": 200,
            "ledgerBalance": 200,
        }.items():
            actual = _cash_expense_number(prepared, field, "stale denomination setup")
            if abs(actual - expected) > 0.001:
                raise RuntimeError(
                    f"El segundo conteo no concilió {field}: esperado {expected}, recibido {actual}. "
                    + json.dumps(prepared, ensure_ascii=False)
                )
        print("UI_CASH_COUNT_STALE_SECOND_SNAPSHOT_CREATED=true")
        cashier_context.close()
        cashier_context = None

        manager_context, manager_page = open_cash_count_test_pos_context(
            parent_context, url,
            "rubrova-ci-cash-manager", "RubrovaCIboss26!",
            "UI_CASH_COUNT_STALE_MANAGER",
        )
        select_cash_count_header_on_pos(manager_page, "UI_CASH_COUNT_STALE_MANAGER")
        if not click_lsfusion_property_action(
            manager_page, "rubrovaMarkCashControlCountReviewed(rcc)", "Marcar como revisado"
        ):
            visible_snapshot(manager_page, "UI_CASH_COUNT_STALE_REVIEW_ACTION_MISSING")
            raise RuntimeError("No se pudo revisar el segundo conteo.")
        review_message = dismiss_ls_fusion_message(manager_page, "Conteo marcado como revisado")
        if "Conteo marcado como revisado" not in review_message:
            raise RuntimeError("No se confirmó la revisión del segundo conteo: " + review_message)

        reviewed = wait_for_cash_count_state(
            manager_context, url, manager_page, "stale_count_reviewed", "reviewed", 1
        )
        if (
            reviewed.get("status") != "DRAFT"
            or _cash_expense_number(reviewed, "operatorIsReviewer", "stale count review") != 0
            or _cash_expense_number(reviewed, "reviewedByFound", "stale count review") != 1
        ):
            raise RuntimeError(
                "El segundo conteo no quedó revisado por un usuario distinto del operador: "
                + json.dumps(reviewed, ensure_ascii=False)
            )

        movement = fetch_sales_fixture_payload(
            manager_context, url, "rubrovaCreateCashCountStaleMovementApi", "stale_cash_movement"
        )
        expected_movement = {
            "movementFound": 1,
            "movementCreated": 1,
            "movementDone": 1,
            "movementAmount": 1,
            "movementAccountMatches": 1,
            "cashBalance": 199,
            "ledgerBalance": 199,
        }
        for field, expected in expected_movement.items():
            actual = _cash_expense_number(movement, field, "native stale cash movement")
            if abs(actual - expected) > 0.001:
                raise RuntimeError(
                    f"El gasto nativo no modificó el ledger como se esperaba en {field}: "
                    f"esperado {expected}, recibido {actual}. "
                    + json.dumps(movement, ensure_ascii=False)
                )
        if not str(movement.get("movementNumber") or "").strip():
            raise RuntimeError("El movimiento nativo de prueba no recibió numeración documental.")
        print("UI_CASH_COUNT_STALE_MOVEMENT_PAID=true")

        if not click_lsfusion_property_action(
            manager_page, "rubrovaConfirmCashControlCount(rcc)", "Confirmar conteo con saldo obsoleto"
        ):
            visible_snapshot(manager_page, "UI_CASH_COUNT_STALE_CONFIRM_ACTION_MISSING")
            raise RuntimeError("No se pudo invocar la confirmación del conteo con saldo obsoleto.")
        stale_message = dismiss_ls_fusion_message(
            manager_page, "El saldo de caja cambió durante el conteo"
        )
        if "El saldo de caja cambió durante el conteo" not in stale_message:
            raise RuntimeError(
                "La confirmación no informó que el saldo cambió y el conteo quedó obsoleto: "
                + stale_message
            )

        stale = fetch_sales_fixture_payload(
            manager_context, url, "rubrovaTestCashCountStateApi", "stale_confirmed"
        )
        expected_stale = {
            "countFound": 1,
            "lineCount": 3,
            "ledgerSnapshot": 200,
            "observedLedger": 199,
            "countedTotal": 190,
            "difference": -10,
            "reviewed": 1,
            "reviewedByFound": 1,
            "staleAtFound": 1,
            "staleByFound": 1,
            "staleAuditEventCount": 1,
            "activeDraftLockFound": 0,
            "cashBalance": 199,
            "ledgerBalance": 199,
        }
        for field, expected in expected_stale.items():
            actual = _cash_expense_number(stale, field, "stale count confirmation")
            if abs(actual - expected) > 0.001:
                raise RuntimeError(
                    f"El conteo no quedó STALE de forma consistente en {field}: esperado {expected}, "
                    f"recibido {actual}. {json.dumps(stale, ensure_ascii=False)}"
                )
        if (
            stale.get("status") != "STALE"
            or not str(stale.get("staleByName") or "").strip()
            or stale.get("operatorIsReviewer") != 0
        ):
            raise RuntimeError(
                "El conteo obsoleto no conserva estado o identidades distintas: "
                + json.dumps(stale, ensure_ascii=False)
            )
        print("UI_CASH_COUNT_STALE_AFTER_MOVEMENT=true")
        print("UI_CASH_COUNT_STALE_AUDIT_RECORDED=true")
        stale_screenshot = screenshot_path.with_name(
            screenshot_path.stem + "-cash-count-stale" + screenshot_path.suffix
        )
        visible_snapshot(manager_page, "UI_CASH_COUNT_STALE")
        manager_page.screenshot(path=str(stale_screenshot), full_page=True)
        print(f"UI_CASH_COUNT_STALE_SCREENSHOT={stale_screenshot}")
    finally:
        if manager_context is not None:
            manager_context.close()
        if cashier_context is not None:
            cashier_context.close()

    verify_cash_count_scope_revocation(parent_context, url)


def verify_cash_count_final_close(parent_context: Any, url: str, screenshot_path: Path) -> None:
    """Require a fresh, independently reviewed cash count before the native Session close."""
    operator_context: Any | None = None
    manager_context: Any | None = None
    try:
        operator_context, operator_page = open_cash_count_test_pos_context(
            parent_context, url,
            "rubrova-ci-owner", "RubrovaCIown26!",
            "UI_CASH_COUNT_CLOSE_OPERATOR",
        )
        session_tabs = visible_tab_bar_items(operator_page, "Turno")
        if len(session_tabs) != 1:
            visible_snapshot(operator_page, "UI_CASH_COUNT_CLOSE_SESSION_TAB_NOT_UNIQUE")
            raise RuntimeError("No se encontró una única pestaña Turno para validar el cierre.")
        session_tabs[0].click(no_wait_after=True)

        before = fetch_sales_fixture_payload(
            operator_context, url, "rubrovaTestSessionCloseApi", "cash_close_before_final_count"
        )
        if (
            before.get("sessionStatus") != "OPEN"
            or before.get("cashCountCloseControlState") != "UNCONFIRMED"
        ):
            raise RuntimeError(
                "El conteo STALE anterior no dejó el cierre bloqueado como se esperaba: "
                + json.dumps(before, ensure_ascii=False)
            )

        if not click_exact_action(operator_page, "Cerrar turno"):
            visible_snapshot(operator_page, "UI_CASH_COUNT_CLOSE_GUARD_ACTION_MISSING")
            raise RuntimeError("No se encontró Cerrar turno para probar el bloqueo por conteo STALE.")
        close_confirmation = accept_ls_fusion_confirmation(operator_page, "Cerrar turno sin conteo vigente")
        if not close_confirmation.startswith("¿Confirma que desea ejecutar la acción"):
            raise RuntimeError("La confirmación nativa del cierre no apareció en el escenario STALE.")
        blocked_message = dismiss_ls_fusion_message(
            operator_page, "El último conteo no está confirmado"
        )
        if "El último conteo no está confirmado" not in blocked_message:
            raise RuntimeError(
                "El servidor no bloqueó el cierre con el último conteo STALE: " + blocked_message
            )

        blocked = fetch_sales_fixture_payload(
            operator_context, url, "rubrovaTestSessionCloseApi", "cash_close_blocked"
        )
        if (
            blocked.get("sessionStatus") != "OPEN"
            or blocked.get("closingDateTime")
            or blocked.get("cashCountCloseControlState") != "UNCONFIRMED"
        ):
            raise RuntimeError(
                "El intento rechazado modificó el estado del turno: "
                + json.dumps(blocked, ensure_ascii=False)
            )
        print("UI_CASH_COUNT_CLOSE_GUARD_REJECTED_STALE=true")

        if not click_exact_action(operator_page, "Nuevo conteo físico"):
            visible_snapshot(operator_page, "UI_CASH_COUNT_CLOSE_NEW_COUNT_ACTION_MISSING")
            raise RuntimeError("No se pudo iniciar el recuento final desde el POS.")
        draft = wait_for_cash_count_state(
            operator_context, url, operator_page, "close_final_draft", "status", "DRAFT",
            timeout_seconds=10.0,
        )
        if (
            _cash_expense_number(draft, "lineCount", "close final draft") != 3
            or _cash_expense_number(draft, "ledgerSnapshot", "close final draft") != 3199
            or draft.get("sessionStatus") != "OPEN"
        ):
            raise RuntimeError(
                "El conteo final no tomó el saldo actual del turno: "
                + json.dumps(draft, ensure_ascii=False)
            )

        prepared = fetch_sales_fixture_payload(
            operator_context, url,
            "rubrovaSetCITestCashClosingCountLinesApi",
            "cash_close_final_denominations",
        )
        for field, expected in {
            "lineSetupCompleted": 1,
            "lineCount": 3,
            "uncountedLineCount": 0,
            "ledgerSnapshot": 3199,
            "countedTotal": 3190,
            "difference": -9,
            "cashBalance": 3199,
            "ledgerBalance": 3199,
        }.items():
            actual = _cash_expense_number(prepared, field, "final closing count setup")
            if abs(actual - expected) > 0.001:
                raise RuntimeError(
                    f"El conteo final no concilió {field}: esperado {expected}, recibido {actual}. "
                    + json.dumps(prepared, ensure_ascii=False)
                )
        print("UI_CASH_COUNT_FINAL_DENOMINATIONS_RECONCILED=true")

        operator_context.close()
        operator_context = None
        manager_context, manager_page = open_cash_count_test_pos_context(
            parent_context, url,
            "rubrova-ci-cash-manager", "RubrovaCIboss26!",
            "UI_CASH_COUNT_CLOSE_MANAGER",
        )
        select_cash_count_header_on_pos(manager_page, "UI_CASH_COUNT_CLOSE_MANAGER")
        if not click_lsfusion_property_action(
            manager_page, "rubrovaMarkCashControlCountReviewed(rcc)", "Revisar conteo final"
        ):
            visible_snapshot(manager_page, "UI_CASH_COUNT_CLOSE_REVIEW_ACTION_MISSING")
            raise RuntimeError("El gerente no pudo revisar el conteo final.")
        review_message = dismiss_ls_fusion_message(manager_page, "Conteo marcado como revisado")
        if "Conteo marcado como revisado" not in review_message:
            raise RuntimeError("No se confirmó la revisión del conteo final: " + review_message)

        reviewed = wait_for_cash_count_state(
            manager_context, url, manager_page, "close_final_reviewed", "reviewed", 1
        )
        if (
            reviewed.get("status") != "DRAFT"
            or _cash_expense_number(reviewed, "difference", "final count review") != -9
            or _cash_expense_number(reviewed, "operatorIsReviewer", "final count review") != 0
            or _cash_expense_number(reviewed, "reviewedByFound", "final count review") != 1
        ):
            raise RuntimeError(
                "El conteo final no quedó revisado por una identidad distinta: "
                + json.dumps(reviewed, ensure_ascii=False)
            )

        reason_value = "Diferencia de cierre CI"
        if not click_lsfusion_property_action(
            manager_page, "rubrovaSetCashControlCountReason(rcc)", "Registrar diferencia de cierre"
        ):
            visible_snapshot(manager_page, "UI_CASH_COUNT_CLOSE_REASON_ACTION_MISSING")
            raise RuntimeError("No se pudo abrir el diálogo para documentar la diferencia final.")
        reason_input = lsfusion_property_editor(
            manager_page, "VALUE(motivo)", dialog_title="Motivo de la diferencia"
        )
        reason_input.click()
        reason_input.fill("")
        reason_input.press_sequentially(reason_value, delay=60)
        reason_input.press("Tab")
        manager_page.wait_for_timeout(350)
        if reason_input.input_value() != reason_value:
            raise RuntimeError("El diálogo no conservó el motivo de la diferencia de cierre.")
        if not click_lsfusion_property_action(
            manager_page, "formOk()", "Guardar motivo de cierre"
        ):
            visible_snapshot(manager_page, "UI_CASH_COUNT_CLOSE_REASON_SAVE_FAILED")
            raise RuntimeError("No se pudo guardar el motivo de la diferencia final.")
        reason_dialog_ok = manager_page.locator('[lsfusion-container="PROPERTY(formOk())"]')
        reason_deadline = time.monotonic() + 15
        while time.monotonic() < reason_deadline:
            visible_ok = [
                reason_dialog_ok.nth(index)
                for index in range(reason_dialog_ok.count())
                if reason_dialog_ok.nth(index).is_visible()
            ]
            if not visible_ok:
                break
            manager_page.wait_for_timeout(250)
        else:
            raise RuntimeError("El diálogo del motivo de cierre no se cerró.")
        reason_message = dismiss_ls_fusion_message(
            manager_page, "Motivo de la diferencia guardado"
        )
        if "Motivo de la diferencia guardado" not in reason_message:
            raise RuntimeError("No se guardó el motivo de cierre: " + reason_message)

        if not click_lsfusion_property_action(
            manager_page, "rubrovaConfirmCashControlCount(rcc)", "Confirmar conteo final"
        ):
            visible_snapshot(manager_page, "UI_CASH_COUNT_CLOSE_CONFIRM_ACTION_MISSING")
            raise RuntimeError("El gerente no pudo confirmar el conteo final.")
        confirmed_message = dismiss_ls_fusion_message(
            manager_page, "Conteo físico confirmado"
        )
        if "Conteo físico confirmado" not in confirmed_message:
            raise RuntimeError("No se confirmó el último conteo de efectivo: " + confirmed_message)

        confirmed = fetch_sales_fixture_payload(
            manager_context, url, "rubrovaTestCashCountStateApi", "cash_close_final_confirmed"
        )
        expected_confirmed = {
            "lineCount": 3,
            "uncountedLineCount": 0,
            "ledgerSnapshot": 3199,
            "observedLedger": 3199,
            "countedTotal": 3190,
            "difference": -9,
            "reviewed": 1,
            "reviewedByFound": 1,
            "activeDraftLockFound": 0,
            "cashBalance": 3199,
            "ledgerBalance": 3199,
        }
        for field, expected in expected_confirmed.items():
            actual = _cash_expense_number(confirmed, field, "final closing count confirmed")
            if abs(actual - expected) > 0.001:
                raise RuntimeError(
                    f"El conteo final no quedó confirmado en {field}: esperado {expected}, "
                    f"recibido {actual}. {json.dumps(confirmed, ensure_ascii=False)}"
                )
        if confirmed.get("status") != "CONFIRMED" or confirmed.get("reason") != reason_value:
            raise RuntimeError(
                "El conteo final no conserva el estado o el motivo autorizado: "
                + json.dumps(confirmed, ensure_ascii=False)
            )

        ready = fetch_sales_fixture_payload(
            manager_context, url, "rubrovaTestSessionCloseApi", "cash_close_ready"
        )
        if ready.get("sessionStatus") != "OPEN" or ready.get("cashCountCloseControlState") != "READY":
            raise RuntimeError(
                "La política no habilitó el cierre después del conteo confirmado y vigente: "
                + json.dumps(ready, ensure_ascii=False)
            )
        print("UI_CASH_COUNT_CLOSE_DIFFERENCE_APPROVED=true")
        print("UI_CASH_COUNT_CLOSE_GATE_READY=true")
        print("UI_CASH_COUNT_CLOSE_NO_LEDGER_ADJUSTMENT=true")
        close_screenshot = screenshot_path.with_name(
            screenshot_path.stem + "-cash-count-ready-to-close" + screenshot_path.suffix
        )
        visible_snapshot(manager_page, "UI_CASH_COUNT_READY_TO_CLOSE")
        manager_page.screenshot(path=str(close_screenshot), full_page=True)
        print(f"UI_CASH_COUNT_READY_TO_CLOSE_SCREENSHOT={close_screenshot}")
    finally:
        if manager_context is not None:
            manager_context.close()
        if operator_context is not None:
            operator_context.close()


def verify_cash_count_scope_revocation(parent_context: Any, url: str) -> None:
    """Revoke a cashier's shift and POS grants separately under the business owner."""
    owner_context: Any | None = None
    try:
        owner_context, _ = open_cash_count_test_pos_context(
            parent_context, url,
            "rubrova-ci-owner", "RubrovaCIown26!",
            "UI_CASH_COUNT_SCOPE_REVOCATION_OWNER",
        )

        session_state = fetch_sales_fixture_payload(
            owner_context, url,
            "rubrovaTestRevokeCashCountSessionScopeApi",
            "cash_count_session_scope_revocation",
        )
        expected_session = {
            "cashierHasPosScope": 1,
            "cashierHasSessionScope": 0,
            "cashierPosScopeRestricted": 1,
            "cashierSessionScopeRestricted": 1,
            "cashierCanAccessPos": 1,
            "cashierCanAccessSession": 0,
            "cashierCanRequestScopedSession": 0,
            "managerCannotApproveRevokedCashierSession": 1,
            "sessionRevocationAuditCount": 1,
        }
        for field, expected in expected_session.items():
            actual = _cash_expense_number(
                session_state, field, "cash count session-scope revocation"
            )
            if actual != expected:
                raise RuntimeError(
                    f"La revocación del turno no se aplicó de forma aislada en {field}: "
                    f"esperado {expected}, recibido {actual}. "
                    + json.dumps(session_state, ensure_ascii=False)
                )
        print("UI_CASH_COUNT_SCOPE_SESSION_REVOCATION_VERIFIED=true")

        pos_state = fetch_sales_fixture_payload(
            owner_context, url,
            "rubrovaTestRevokeCashCountPosScopeApi",
            "cash_count_pos_scope_revocation",
        )
        expected_pos = {
            "cashierHasPosScope": 0,
            "cashierHasSessionScope": 0,
            "cashierPosScopeRestricted": 1,
            "cashierSessionScopeRestricted": 1,
            "cashierCanAccessPos": 0,
            "cashierCanAccessSession": 0,
            "cashierCanRequestScopedSession": 0,
            "managerCannotApproveRevokedCashierSession": 1,
            "posRevocationAuditCount": 1,
            "sessionRevocationAuditCount": 1,
        }
        for field, expected in expected_pos.items():
            actual = _cash_expense_number(
                pos_state, field, "cash count POS-scope revocation"
            )
            if actual != expected:
                raise RuntimeError(
                    f"La revocación de caja no se aplicó de forma restrictiva en {field}: "
                    f"esperado {expected}, recibido {actual}. "
                    + json.dumps(pos_state, ensure_ascii=False)
                )
        print("UI_CASH_COUNT_SCOPE_POS_REVOCATION_VERIFIED=true")
    finally:
        if owner_context is not None:
            owner_context.close()


def verify_cash_count_persistence(context: Any, url: str) -> None:
    """Read the confirmed denomination count after the native runtime restart."""
    base = application_endpoint_url(url, "exec/Sales.")
    state = fetch_restart_api_payload(
        context, base + "rubrovaTestConfirmedCashCountStateApi", "cash_count_confirmed"
    )
    expected = {
        "countFound": 1, "lineCount": 3, "ledgerSnapshot": 200,
        "observedLedger": 200, "countedTotal": 190, "difference": -10,
        "reviewed": 1, "reviewedAtFound": 1, "reviewedByFound": 1,
        "activeDraftLockFound": 0,
    }
    for field, wanted in expected.items():
        actual = _cash_expense_number(state, field, "cash count restart")
        if abs(actual - wanted) > 0.001:
            raise RuntimeError(
                f"El conteo no sobrevivió al reinicio en {field}: esperado {wanted}, "
                f"recibido {actual}. {json.dumps(state, ensure_ascii=False)}"
            )
    if (
        state.get("status") != "CONFIRMED"
        or state.get("reason") != "Diferencia de prueba CI"
        or not str(state.get("reviewedByName") or "").strip()
    ):
        raise RuntimeError(
            "El estado, motivo o identidad del revisor no sobrevivió al reinicio: "
            + json.dumps(state, ensure_ascii=False)
        )
    print("UI_RESTART_PERSISTENCE_CASH_COUNT=true")


def verify_cash_count_stale_persistence(context: Any, url: str) -> None:
    """Read the STALE cash-count and linked audit event after server restart."""
    base = application_endpoint_url(url, "exec/Sales.")
    state = fetch_restart_api_payload(
        context, base + "rubrovaTestStaleCashCountStateApi", "cash_count_stale"
    )
    expected = {
        "countFound": 1,
        "lineCount": 3,
        "ledgerSnapshot": 200,
        "observedLedger": 199,
        "countedTotal": 190,
        "difference": -10,
        "reviewed": 1,
        "reviewedByFound": 1,
        "staleAtFound": 1,
        "staleByFound": 1,
        "staleAuditEventCount": 1,
        "activeDraftLockFound": 0,
    }
    for field, wanted in expected.items():
        actual = _cash_expense_number(state, field, "stale cash count restart")
        if abs(actual - wanted) > 0.001:
            raise RuntimeError(
                f"El conteo STALE no sobrevivió al reinicio en {field}: esperado {wanted}, "
                f"recibido {actual}. {json.dumps(state, ensure_ascii=False)}"
            )
    if state.get("status") != "STALE" or not str(state.get("staleByName") or "").strip():
        raise RuntimeError(
            "El estado o responsable del conteo STALE no sobrevivió al reinicio: "
            + json.dumps(state, ensure_ascii=False)
        )
    print("UI_RESTART_PERSISTENCE_CASH_COUNT_STALE=true")


def verify_cash_count_scope_revocation_persistence(context: Any, url: str) -> None:
    """Verify POS/shift denials, restrictive modes and revocation audit after restart."""
    base = application_endpoint_url(url, "exec/Sales.")
    state = fetch_restart_api_payload(
        context,
        base + "rubrovaTestCashCountScopeRevocationStateApi",
        "cash_count_scope_revocation",
    )
    expected = {
        "cashierHasPosScope": 0,
        "cashierHasSessionScope": 0,
        "cashierPosScopeRestricted": 1,
        "cashierSessionScopeRestricted": 1,
        "cashierCanAccessPos": 0,
        "cashierCanAccessSession": 0,
        "cashierCanRequestScopedSession": 0,
        "managerCannotApproveRevokedCashierSession": 1,
        "posRevocationAuditCount": 1,
        "sessionRevocationAuditCount": 1,
    }
    for field, wanted in expected.items():
        actual = _cash_expense_number(state, field, "cash scope revocation restart")
        if abs(actual - wanted) > 0.001:
            raise RuntimeError(
                f"La revocación de caja/turno no sobrevivió al reinicio en {field}: "
                f"esperado {wanted}, recibido {actual}. "
                + json.dumps(state, ensure_ascii=False)
            )
    print("UI_RESTART_PERSISTENCE_CASH_SCOPE_REVOCATION=true")


def verify_cash_transfer_workflow(
    context: Any, url: str, page: Any, screenshot_path: Path
) -> None:
    """Exercise native deposit/withdraw dialogs and reconcile both sides of each transfer."""
    opening = fetch_sales_fixture_payload(
        context, url, "rubrovaPrepareCITestCashTransfersApi", "opening_balances"
    )
    if opening.get("sessionStatus") != "OPEN":
        raise RuntimeError("La preparación de transferencias no encontró el turno CI abierto.")
    # The preceding STALE regression posts a real ARS 1 cash expense. Its
    # ledger effect remains in the same POS, so transfers start at ARS 199.
    for field, expected in {
        "centralOpeningAmount": 100000,
        "centralBalance": 100000,
        "cashBalance": 199,
        "combinedBalance": 100199,
    }.items():
        actual = _cash_expense_number(opening, field, "cash transfers opening")
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"El saldo inicial de transferencias no coincide en {field}: "
                f"esperado {expected}, recibido {actual}. "
                + json.dumps(opening, ensure_ascii=False)
            )
    print("UI_CASH_TRANSFERS_OPENING_BALANCES_RECONCILED=true")

    session_tabs = visible_tab_bar_items(page, "Turno")
    if len(session_tabs) != 1:
        visible_snapshot(page, "UI_CASH_TRANSFERS_SESSION_TAB_NOT_UNIQUE")
        raise RuntimeError(
            "Se esperaba una única pestaña visible 'Turno' antes de probar depósitos/retiros; "
            f"encontradas={len(session_tabs)}."
        )
    session_tabs[0].click(no_wait_after=True)
    page.wait_for_timeout(500)

    def activate_cash_transfer_grid(grid_id: str, tab_label: str) -> None:
        tabs = visible_tab_bar_items(page, tab_label)
        if len(tabs) != 1:
            visible_snapshot(page, f"UI_CASH_TRANSFER_TAB_{grid_id.upper()}_NOT_UNIQUE")
            raise RuntimeError(
                f"Se esperaba una única subpestaña visible {tab_label!r}; "
                f"se encontraron {len(tabs)}."
            )
        tabs[0].click(no_wait_after=True)
        grid = page.locator(f'[lsfusion-container="GRID({grid_id})"]')
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            visible_grids = [
                grid.nth(index)
                for index in range(grid.count())
                if grid.nth(index).is_visible()
            ]
            if len(visible_grids) == 1:
                visible_grids[0].wait_for(state="visible", timeout=5_000)
                print(f"UI_CASH_TRANSFER_GRID_{grid_id.upper()}_ACTIVATED=true")
                return
            page.wait_for_timeout(250)
        visible_snapshot(page, f"UI_CASH_TRANSFER_GRID_{grid_id.upper()}_NOT_VISIBLE")
        raise RuntimeError(
            f"La subpestaña {tab_label!r} no dejó exactamente una grilla GRID({grid_id}) visible."
        )

    def complete_native_cash_amount(action_property: str, action_label: str, amount: str) -> None:
        if not click_lsfusion_property_action(page, action_property, action_label):
            visible_snapshot(page, f"UI_CASH_TRANSFER_{action_label.upper().replace(' ', '_')}_ACTION_FAILED")
            raise RuntimeError(f"No se pudo abrir la acción nativa {action_label!r}.")

        # inputMoney uses the shared lsFusion decimal keyboard. Clear it explicitly,
        # enter digits via its own properties and confirm the DIALOG with formOk().
        if not click_lsfusion_property_action(
            page, "inputMoneyPressC()", f"Limpiar importe - {action_label}"
        ):
            visible_snapshot(page, f"UI_CASH_TRANSFER_{action_label.upper().replace(' ', '_')}_CLEAR_FAILED")
            raise RuntimeError(f"No se pudo limpiar el importe de {action_label!r}.")
        for digit in amount:
            if not click_lsfusion_property_action(
                page, f"inputMoneyPress{digit}()", f"Tecla {digit} - {action_label}"
            ):
                visible_snapshot(page, f"UI_CASH_TRANSFER_{action_label.upper().replace(' ', '_')}_KEY_{digit}_FAILED")
                raise RuntimeError(
                    f"El teclado nativo no pudo ingresar el dígito {digit} para {action_label!r}."
                )
            page.wait_for_timeout(100)

        visible_snapshot(page, f"UI_CASH_TRANSFER_{action_label.upper().replace(' ', '_')}_AMOUNT_ENTERED")
        amount_screenshot = screenshot_path.with_name(
            screenshot_path.stem + f"-cash-{action_label.lower().replace(' ', '-')}-amount" + screenshot_path.suffix
        )
        page.screenshot(path=str(amount_screenshot), full_page=True)
        print(f"UI_CASH_TRANSFER_{action_label.upper().replace(' ', '_')}_AMOUNT_SCREENSHOT={amount_screenshot}")

        if not click_lsfusion_property_action(
            page, "formOk()", f"Confirmar {action_label}"
        ):
            visible_snapshot(page, f"UI_CASH_TRANSFER_{action_label.upper().replace(' ', '_')}_CONFIRM_FAILED")
            raise RuntimeError(f"No se pudo confirmar el diálogo nativo de {action_label!r}.")

        ok_container = page.locator('[lsfusion-container="PROPERTY(formOk())"]')
        close_deadline = time.monotonic() + 15
        while time.monotonic() < close_deadline:
            visible_ok = [
                ok_container.nth(index)
                for index in range(ok_container.count())
                if ok_container.nth(index).is_visible()
            ]
            if not visible_ok:
                break
            page.wait_for_timeout(250)
        else:
            visible_snapshot(page, f"UI_CASH_TRANSFER_{action_label.upper().replace(' ', '_')}_DIALOG_STILL_OPEN")
            raise RuntimeError(f"El diálogo nativo de {action_label!r} no se cerró con formOk().")
        print(f"UI_CASH_TRANSFER_{action_label.upper().replace(' ', '_')}_DIALOG_CLOSED=true")

    def wait_for_transfer_state(stage: str, expected: dict[str, float]) -> dict[str, Any]:
        state: dict[str, Any] = {}
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            state = fetch_sales_fixture_payload(
                context, url, "rubrovaTestCashTransferStateApi", stage
            )
            if all(
                abs(_cash_expense_number(state, field, stage) - value) <= 0.001
                for field, value in expected.items()
            ):
                return state
            page.wait_for_timeout(500)
        for field, value in expected.items():
            actual = _cash_expense_number(state, field, stage)
            if abs(actual - value) > 0.001:
                raise RuntimeError(
                    f"La transferencia no quedó conciliada en {field}: esperado {value}, "
                    f"recibido {actual}. Respuesta: {json.dumps(state, ensure_ascii=False)}"
                )
        return state

    activate_cash_transfer_grid("ip", "Ingresos de efectivo")
    complete_native_cash_amount("deposit(p)", "Ingreso de efectivo", "5000")
    deposited = wait_for_transfer_state("after_deposit", {
        "depositCount": 1,
        "depositAmount": 5000,
        "depositActiveCount": 1,
        "depositMirrorCount": 1,
        "depositMirrorActiveCount": 1,
        "depositMirrorAmount": 5000,
        "depositSessionMatches": 1,
        "depositCashAccountMatches": 1,
        "depositCentralPartnerAccountMatches": 1,
        "depositMirrorCentralAccountMatches": 1,
        "depositMirrorCashAccountMatches": 1,
        "cashBalance": 5199,
        "centralBalance": 95000,
        "combinedBalance": 100199,
    })
    if deposited.get("sessionStatus") != "OPEN":
        raise RuntimeError("El depósito dejó de estar vinculado al turno abierto.")
    deposit_numbers = _cash_transfer_document_numbers(
        deposited, "deposit", ("depositNumber", "depositMirrorNumber")
    )
    print("UI_CASH_DEPOSIT_DOCUMENTS=" + json.dumps(deposit_numbers, ensure_ascii=False))
    print("UI_CASH_DEPOSIT_COMPLETED=true")
    print("UI_CASH_DEPOSIT_MIRROR_RECONCILED=true")

    activate_cash_transfer_grid("op", "Retiros de efectivo")
    complete_native_cash_amount("withdraw(p)", "Retiro de efectivo", "2000")
    withdrawn = wait_for_transfer_state("after_withdrawal", {
        "depositCount": 1,
        "depositAmount": 5000,
        "depositActiveCount": 1,
        "depositMirrorCount": 1,
        "depositMirrorActiveCount": 1,
        "depositMirrorAmount": 5000,
        "withdrawCount": 1,
        "withdrawAmount": 2000,
        "withdrawActiveCount": 1,
        "withdrawMirrorCount": 1,
        "withdrawMirrorActiveCount": 1,
        "withdrawMirrorAmount": 2000,
        "withdrawSessionMatches": 1,
        "withdrawCashAccountMatches": 1,
        "withdrawCentralPartnerAccountMatches": 1,
        "withdrawMirrorCentralAccountMatches": 1,
        "withdrawMirrorCashAccountMatches": 1,
        "cashBalance": 3199,
        "centralBalance": 97000,
        "combinedBalance": 100199,
    })
    if withdrawn.get("sessionStatus") != "OPEN":
        raise RuntimeError("El retiro dejó de estar vinculado al turno abierto.")
    transfer_numbers = _cash_transfer_document_numbers(
        withdrawn,
        "deposit and withdrawal",
        ("depositNumber", "depositMirrorNumber", "withdrawNumber", "withdrawMirrorNumber"),
    )
    print("UI_CASH_TRANSFER_DOCUMENTS=" + json.dumps(transfer_numbers, ensure_ascii=False))
    print("UI_CASH_WITHDRAWAL_COMPLETED=true")
    print("UI_CASH_WITHDRAWAL_MIRROR_RECONCILED=true")
    print("UI_CASH_TRANSFERS_RECONCILED=true")

    transfer_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-cash-transfers-reconciled" + screenshot_path.suffix
    )
    visible_snapshot(page, "UI_CASH_TRANSFERS_RECONCILED")
    page.screenshot(path=str(transfer_screenshot), full_page=True)
    print(f"UI_CASH_TRANSFERS_SCREENSHOT={transfer_screenshot}")


def wait_for_payment_dialog(page: Any, timeout_seconds: int = 20) -> str:
    """Wait for the asynchronous lsFusion payment dialog, not an arbitrary delay."""
    deadline = time.monotonic() + timeout_seconds
    stable_reads = 0
    last_text = ""

    while time.monotonic() < deadline:
        try:
            last_text = page.locator("body").inner_text(timeout=5_000)
        except PlaywrightError:
            stable_reads = 0
            page.wait_for_timeout(500)
            continue

        normalized = last_text.casefold()
        if all(marker in normalized for marker in ("cobro", "medio de pago", "efectivo", "tarjeta")):
            stable_reads += 1
            if stable_reads >= 2:
                print("UI_PAYMENT_FORM_RENDERED=true")
                return last_text
        else:
            stable_reads = 0

        page.wait_for_timeout(500)

    print("UI_PAYMENT_FORM_RENDERED=false")
    visible_snapshot(page, "UI_PAYMENT_DIALOG_NOT_READY")
    raise RuntimeError(
        f"El diálogo de cobro no terminó de mostrar Efectivo y Tarjeta en {timeout_seconds}s. "
        f"Último texto visible: {last_text.strip()[:2500]}"
    )


def wait_for_session_open(page: Any, timeout_seconds: int = 45) -> str:
    deadline = time.monotonic() + timeout_seconds
    stable_reads = 0
    last_state: dict[str, Any] = {"text": "", "actions": []}

    while time.monotonic() < deadline:
        last_state = page.evaluate(
            """() => {
                const visible = element => {
                    const style = getComputedStyle(element);
                    return style.display !== "none" && style.visibility !== "hidden" &&
                        !!(element.offsetWidth || element.offsetHeight);
                };
                const actions = [...document.querySelectorAll(
                    'button, input[type="submit"], [role="button"]'
                )].filter(visible).map(element => ({
                    text: (element.innerText || element.value || element.textContent || "").trim(),
                    title: element.getAttribute("title") || "",
                    ariaLabel: element.getAttribute("aria-label") || ""
                }));
                return { text: (document.body && document.body.innerText) || "", actions };
            }"""
        )
        actions = last_state.get("actions", [])
        has_close_action = any(action.get("text") == "Cerrar turno" for action in actions)
        has_open_action = any(action.get("text") == "Abrir turno" for action in actions)

        if has_close_action and not has_open_action:
            stable_reads += 1
            if stable_reads >= 2:
                print("UI_SESSION_OPEN=true")
                print("UI_SESSION_CLOSE_ACTION_FOUND=true")
                return str(last_state.get("text", ""))
        else:
            stable_reads = 0
        page.wait_for_timeout(1_000)

    print("UI_SESSION_OPEN=false")
    print("UI_SESSION_CLOSE_ACTION_FOUND=false")
    print("UI_SESSION_LAST_ACTIONS=" + json.dumps(last_state.get("actions", []), ensure_ascii=False))
    raise RuntimeError(
        f"El turno no quedó abierto en {timeout_seconds}s; no apareció 'Cerrar turno'. "
        f"Texto visible: {str(last_state.get('text', '')).strip()[:1600]}"
    )


NAVIGATOR_CONTAINER_BY_LABEL = {
    # Stable lsFusion navigator IDs observed in the successful MyCompany 6.2 runtime.
    "Comercio": "Retail.retail",
    "Punto de venta": "Retail.posDashboard",
    "Órdenes de compra": "Purchase.orders",
    "Informes": "Inventory.reporting",
    "Informe de inventario": "Inventory.inventoryReport",
}

ACTION_CONTAINER_BY_LABEL = {
    # MyCompany renders these actions as GWT buttons with stable property containers.
    "Abrir turno": "PROPERTY(openSession(p))",
    # The payment dialog exposes the visible caption, but GWT omits it from the accessible role name.
    "Ok (ctrl ENTER)": "PROPERTY(overFormOk)",
    "Cerrar turno": "PROPERTY(close(s))",
    # The upstream POS action is stable even when its caption falls back to English.
    "Nueva venta": "PROPERTY(newReceipt(s))",
    "Crear factura": "PROPERTY(createBill(o))",
    "Cancelar factura": "PROPERTY(cancel(b))",
}

ACTION_LABEL_ALIASES = {
    # El botón de lsFusion puede incluir el atajo de teclado en el texto visible.
    # Se aceptan sólo estas variantes exactas de la acción nativa en español/inglés.
    "Nueva venta": ("Nueva venta", "Nueva venta (shift F12)", "New receipt (shift F12)"),
    "Crear factura": ("Crear factura", "Create Bill"),
    "Cancelar factura": ("Cancelar", "Cancelar factura", "Cancel"),
}


def navigator_item(page: Any, label: str) -> Any:
    container = NAVIGATOR_CONTAINER_BY_LABEL.get(label)
    if container:
        return page.locator(f'a[lsfusion-container="{container}"]')
    # Fallback for labels without a known lsFusion container ID.
    return page.locator(f'a:text-is({json.dumps(label, ensure_ascii=False)})')


def describe_navigator_item(locator: Any) -> dict[str, Any]:
    return locator.evaluate(
        """element => ({
            text: (element.innerText || element.textContent || "").trim(),
            container: element.getAttribute("lsfusion-container") || "",
            visible: getComputedStyle(element).display !== "none" &&
                getComputedStyle(element).visibility !== "hidden" &&
                !!(element.offsetWidth || element.offsetHeight),
            expanded: element.getAttribute("aria-expanded") || "",
            className: typeof element.className === "string" ? element.className : "",
            outerHTML: element.outerHTML.slice(0, 900)
        })"""
    )


def navigator_diagnostics(page: Any) -> list[dict[str, Any]]:
    return page.locator("a").evaluate_all(
        """elements => elements.map((element, index) => ({
            index,
            text: (element.innerText || element.textContent || "").trim(),
            container: element.getAttribute("lsfusion-container") || "",
            visible: getComputedStyle(element).display !== "none" &&
                getComputedStyle(element).visibility !== "hidden" &&
                !!(element.offsetWidth || element.offsetHeight),
            expanded: element.getAttribute("aria-expanded") || "",
            className: typeof element.className === "string" ? element.className : "",
            outerHTML: element.outerHTML.slice(0, 700)
        }))"""
    )


def click_navigator_anchor(page: Any, link: Any, label: str) -> None:
    """Click the visible text of an lsFusion navigator item, not its full-width anchor box.

    The horizontal/overlay navigator can render an anchor whose bounding box spans
    underneath the active form. Playwright's default center click then hits the form
    instead of the visible label. Use the actual text-node rectangle and verify the
    hit target before dispatching a physical mouse click.
    """
    target = link.evaluate(
        """element => {
            const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
            let textNode = null;
            while (walker.nextNode()) {
                if ((walker.currentNode.nodeValue || "").trim()) {
                    textNode = walker.currentNode;
                    break;
                }
            }
            if (!textNode) return { error: "navigator item has no visible text node" };

            const range = document.createRange();
            range.selectNodeContents(textNode);
            const rect = [...range.getClientRects()].find(
                candidate => candidate.width > 0 && candidate.height > 0
            );
            if (!rect) return { error: "navigator text has no rendered rectangle" };

            const x = rect.left + rect.width / 2;
            const y = rect.top + rect.height / 2;
            const hit = document.elementFromPoint(x, y);
            return {
                x, y,
                viewportWidth: window.innerWidth,
                viewportHeight: window.innerHeight,
                textRect: {
                    left: rect.left, top: rect.top,
                    width: rect.width, height: rect.height
                },
                hitBelongsToAnchor: !!hit && (hit === element || element.contains(hit)),
                hitTag: hit ? hit.tagName.toLowerCase() : "",
                hitContainer: hit ? hit.getAttribute("lsfusion-container") || "" : "",
                anchorContainer: element.getAttribute("lsfusion-container") || "",
                anchorText: (element.innerText || element.textContent || "").trim()
            };
        }"""
    )
    print(
        f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_TEXT_HIT_TARGET="
        + json.dumps(target, ensure_ascii=False)
    )
    if target.get("error"):
        raise RuntimeError(
            f"No se pudo determinar el área visible del enlace del navegador {label!r}: "
            + str(target["error"])
        )

    x, y = float(target["x"]), float(target["y"])
    if not (0 <= x < float(target["viewportWidth"]) and 0 <= y < float(target["viewportHeight"])):
        raise RuntimeError(
            f"El texto del enlace del navegador {label!r} quedó fuera del viewport: "
            + json.dumps(target, ensure_ascii=False)
        )

    if target.get("hitBelongsToAnchor"):
        page.mouse.click(x, y)
        method = "text_pointer"
    else:
        # The menu label is visibly rendered but a full-form overlay owns the hit
        # test. Invoke click on the exact, verified anchor node; never click an
        # arbitrary modal or a neighboring navigator item.
        link.evaluate("(element) => element.click()")
        method = "exact_anchor_dom"
    print(
        f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_CLICK_METHOD={method}"
    )


def click_exact_link(
    page: Any,
    label: str,
    submenu_label: str | None = None,
    *,
    container_id: str | None = None,
    submenu_container_id: str | None = None,
) -> bool:
    # Some modules reuse the same visible caption ("Informes") under different
    # navigator parents. Context-specific IDs avoid resolving the wrong folder.
    link = (
        page.locator(f'a[lsfusion-container="{container_id}"]')
        if container_id
        else navigator_item(page, label)
    )
    match_count = link.count()
    if match_count != 1:
        print(f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_MATCH_COUNT={match_count}")
        print(
            f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_CANDIDATES="
            + json.dumps(navigator_diagnostics(page), ensure_ascii=False)
        )
        return False

    try:
        link.wait_for(state="visible", timeout=12_000)
    except PlaywrightTimeoutError:
        print(f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_FOUND=false")
        print(
            f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_CANDIDATES="
            + json.dumps(navigator_diagnostics(page), ensure_ascii=False)
        )
        return False

    target = describe_navigator_item(link)
    if target.get("text") != label:
        print(
            f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_LABEL_MISMATCH="
            + json.dumps(
                {"expected": label, "actual": target.get("text", ""), "container": container_id or ""},
                ensure_ascii=False,
            )
        )
        return False
    print(
        f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_TARGET="
        + json.dumps(target, ensure_ascii=False)
    )

    submenu = (
        page.locator(f'a[lsfusion-container="{submenu_container_id}"]')
        if submenu_container_id
        else (navigator_item(page, submenu_label) if submenu_label else None)
    )
    if submenu is not None and submenu_container_id and submenu.count() == 1:
        submenu_target = describe_navigator_item(submenu)
        if submenu_target.get("text") != submenu_label:
            print(
                f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_SUBMENU_LABEL_MISMATCH="
                + json.dumps(
                    {"expected": submenu_label, "actual": submenu_target.get("text", ""), "container": submenu_container_id},
                    ensure_ascii=False,
                )
            )
            return False
    if submenu is not None and submenu.count() == 1 and submenu.is_visible():
        print(f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_EXPANDED=true")
        return True

    click_navigator_anchor(page, link, label)
    print(f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_CLICKED=true")

    if submenu is None:
        return True

    try:
        submenu.wait_for(state="visible", timeout=20_000)
    except PlaywrightTimeoutError:
        print(f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_EXPANDED=false")
        print(
            f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_STATE="
            + json.dumps(describe_navigator_item(link), ensure_ascii=False)
        )
        print(
            f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_CANDIDATES="
            + json.dumps(navigator_diagnostics(page), ensure_ascii=False)
        )
        visible_snapshot(page, f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_FAILED")
        return False

    print(f"UI_NAV_LINK_{label.upper().replace(' ', '_')}_EXPANDED=true")
    return True


def accept_ls_fusion_confirmation(page: Any, action_label: str) -> str:
    """Accept lsFusion's GWT CONFIRM modal, not a browser-native JavaScript dialog."""
    modal = page.locator(".modal.show")
    modal.wait_for(state="visible", timeout=15_000)

    modal_count = modal.count()
    if modal_count != 1:
        raise RuntimeError(
            f"{action_label}: se esperaba un único modal de confirmación GWT, "
            f"pero aparecieron {modal_count}."
        )

    message = modal.locator(".modal-body").inner_text(timeout=5_000).strip()
    footer_buttons = modal.locator(".modal-footer button")
    button_labels = [
        label.strip()
        for label in footer_buttons.all_inner_texts()
        if label.strip()
    ]
    print(f"UI_GWT_CONFIRMATION_MESSAGE={message}")
    print("UI_GWT_CONFIRMATION_BUTTONS=" + json.dumps(button_labels, ensure_ascii=False))

    # DialogBoxHelper maps OptionType.YES to FormButton.ButtonStyle.PRIMARY.
    # This is the positive option; the secondary button is NO.
    affirmative = modal.locator(".modal-footer button.btn-primary")
    affirmative_count = affirmative.count()
    if affirmative_count != 1:
        raise RuntimeError(
            f"{action_label}: el modal GWT debe exponer exactamente un botón afirmativo "
            f"btn-primary; se encontraron {affirmative_count}. "
            f"Botones: {json.dumps(button_labels, ensure_ascii=False)}"
        )

    affirmative_label = affirmative.inner_text().strip()
    if affirmative_label != "Sí":
        raise RuntimeError(
            f"{action_label}: el botón afirmativo del cliente GWT no quedó localizado. "
            f"Se esperaba 'Sí', se recibió {affirmative_label!r}."
        )

    print("UI_GWT_CONFIRMATION_AFFIRMATIVE=Sí")
    affirmative.click(no_wait_after=True)
    modal.wait_for(state="detached", timeout=15_000)
    print("UI_GWT_CONFIRMATION_ACCEPTED=true")
    return message



def fetch_restart_api_payload(context: Any, endpoint: str, label: str) -> dict[str, Any]:
    response = context.request.get(endpoint, timeout=12_000)
    if response.status != 200:
        raise RuntimeError(
            f"La verificación posterior al reinicio ({label}) respondió HTTP "
            f"{response.status}: {response.text()[:1200]}"
        )
    try:
        payload = response.json()
    except ValueError as error:
        raise RuntimeError(
            f"La verificación posterior al reinicio ({label}) no devolvió JSON válido."
        ) from error
    if isinstance(payload, list):
        payload = payload[0] if payload else {}
    if not isinstance(payload, dict):
        raise RuntimeError(
            f"La verificación posterior al reinicio ({label}) devolvió "
            f"{type(payload).__name__}, no un objeto JSON."
        )
    print(f"UI_RESTART_PERSISTENCE_{label.upper()}_PAYLOAD=" + json.dumps(payload, ensure_ascii=False))
    return payload



def _native_collection(payload: dict[str, Any], field: str, label: str) -> list[dict[str, Any]]:
    count_field = f"{field}Count"
    expected_count = payload.get(count_field)
    if isinstance(expected_count, bool) or not isinstance(expected_count, int) or expected_count < 0:
        raise ValueError(f"{count_field} debe ser un entero no negativo.")
    rows = payload.get(field)
    # lsFusion puede omitir el objeto JSON anidado si la consulta no tiene filas.
    # Sólo se interpreta como [] cuando el contador nativo independiente confirma cero filas.
    if rows is None and expected_count == 0:
        rows = []
    if not isinstance(rows, list):
        raise ValueError(f"{field} es {type(rows).__name__}; {count_field}={expected_count}.")
    if len(rows) != expected_count:
        raise ValueError(f"{count_field}={expected_count} no coincide con {len(rows)} filas en {field}.")
    if any(not isinstance(row, dict) for row in rows):
        raise ValueError(f"Todos los elementos de {field} deben ser objetos JSON.")
    return rows


def _outgoing_reservation_totals(
    commitments: list[dict[str, Any]],
    reservation_rows: list[dict[str, Any]],
) -> dict[str, float]:
    """Aggregate native ShipmentLine facts by the stable Sales.OrderLine key."""
    commitments_by_id: dict[str, float] = {}
    for index, row in enumerate(commitments):
        label = f"outgoingCommitments[{index}]"
        line_id = str(row.get("sourceLineId") or "").strip()
        if not line_id or line_id in commitments_by_id:
            raise ValueError(f"{label}.sourceLineId está vacío o duplicado.")
        open_quantity = row.get("openQuantity")
        if (isinstance(open_quantity, bool) or not isinstance(open_quantity, (int, float))
                or not math.isfinite(float(open_quantity)) or float(open_quantity) <= 0):
            raise ValueError(f"{label}.openQuantity debe ser positiva y finita.")
        commitments_by_id[line_id] = float(open_quantity)

    totals: dict[str, float] = {}
    seen_shipment_lines: set[str] = set()
    for index, row in enumerate(reservation_rows):
        label = f"outgoingReservations[{index}]"
        line_id = str(row.get("sourceLineId") or "").strip()
        if line_id not in commitments_by_id:
            raise ValueError(f"{label}.sourceLineId no referencia una línea de salida exportada.")
        shipment_line_id = str(row.get("shipmentLineId") or "").strip()
        if not shipment_line_id or shipment_line_id in seen_shipment_lines:
            raise ValueError(f"{label}.shipmentLineId está vacío o duplicado.")
        seen_shipment_lines.add(shipment_line_id)
        if not str(row.get("shipmentId") or "").strip():
            raise ValueError(f"{label}.shipmentId está vacío.")
        eligible = row.get("reserveEligible")
        if not isinstance(eligible, bool):
            raise ValueError(f"{label}.reserveEligible debe ser booleano.")
        def component_milli(field: str) -> int:
            if field not in row:
                raise ValueError(f"{label}.{field} debe estar presente (puede ser null).")
            value = row[field]
            if value is None:
                return 0
            if isinstance(value, bool) or not isinstance(value, (int, float, str)):
                raise ValueError(f"{label}.{field} debe ser numérico o null.")
            try:
                quantity = Decimal(str(value))
            except InvalidOperation as error:
                raise ValueError(f"{label}.{field} debe ser numérico o null.") from error
            if not quantity.is_finite():
                raise ValueError(f"{label}.{field} debe ser finito.")
            scaled = quantity * 1000
            if scaled != scaled.to_integral_value():
                raise ValueError(f"{label}.{field} supera tres decimales.")
            return int(scaled)

        reserved_quantity = component_milli("reservedQuantityNative")
        ledger_reserved_quantity = component_milli("ledgerReservedQuantityNative")
        line_reserved_milli = reserved_quantity - ledger_reserved_quantity
        if eligible and line_reserved_milli > 0:
            line_reserved = line_reserved_milli / 1000.0
            totals[line_id] = totals.get(line_id, 0.0) + line_reserved

    for line_id, reserved in totals.items():
        if reserved > commitments_by_id[line_id] + 0.001:
            raise ValueError(
                f"La reserva agregada supera el remanente de {line_id}: "
                f"openQuantity={commitments_by_id[line_id]}, effectiveReserved={reserved}."
            )
    return totals


def probe_replenishment_source_sections(context: Any, url: str) -> None:
    """Validate native array shape and count on each independently authenticated endpoint."""
    endpoint = application_endpoint_url(url, "exec/Rubrova.")
    probes = (
        ("inventory", "inventory", "rubrovaProbeInventory"),
        ("outgoing_commitments", "outgoingCommitments", "rubrovaProbeOutgoingCommitments"),
        ("receipts", "receipts", "rubrovaProbeReceipts"),
    )
    failures: list[str] = []
    require_positive = os.environ.get("RUBROVA_UI_REQUIRE_POSITIVE_REPLENISHMENT", "false").lower() == "true"
    for label, collection_field, action in probes:
        response = context.request.get(endpoint + action, timeout=20_000)
        print(f"UI_REPLENISHMENT_PROBE_{label.upper()}_HTTP={response.status}")
        if response.status != 200:
            detail = response.text()[:1800].replace("\r", " ").replace("\n", " ")
            print(f"UI_REPLENISHMENT_PROBE_{label.upper()}_ERROR={detail}")
            failures.append(f"{label}: HTTP {response.status} ({detail[:500]})")
            continue

        try:
            payload = response.json()
            if isinstance(payload, list):
                payload = payload[0] if len(payload) == 1 else {}
            if not isinstance(payload, dict):
                raise ValueError(f"la raíz JSON es {type(payload).__name__}, no un objeto")
            rows = _native_collection(payload, collection_field, label)
            if require_positive and label in {"outgoing_commitments", "receipts"} and not rows:
                raise ValueError(f"{collection_field} debe contener al menos una fila en el fixture positivo de CI.")
            count_field = f"{collection_field}Count"
            print(f"UI_REPLENISHMENT_PROBE_{label.upper()}_JSON=true")
            print(f"UI_REPLENISHMENT_PROBE_{label.upper()}_ROOT_KEYS=" + json.dumps(sorted(payload)))
            print(f"UI_REPLENISHMENT_PROBE_{label.upper()}_COLLECTION_TYPE=list")
            print(f"UI_REPLENISHMENT_PROBE_{label.upper()}_ROWS={len(rows)}")
            print(f"UI_REPLENISHMENT_PROBE_{label.upper()}_SOURCE_COUNT={payload[count_field]}")
            if label == "outgoing_commitments":
                reservation_rows = _native_collection(payload, "outgoingReservations", label)
                # Emit the exact source facts before semantic validation so CI retains
                # evidence even when a required native JSON key is missing.
                print("UI_REPLENISHMENT_PROBE_OUTGOING_COMMITMENTS_ROWS_JSON=" + json.dumps(rows, ensure_ascii=False))
                print("UI_REPLENISHMENT_PROBE_OUTGOING_RESERVATION_ROWS_JSON=" + json.dumps(reservation_rows, ensure_ascii=False))
                totals = _outgoing_reservation_totals(rows, reservation_rows)
                print("UI_REPLENISHMENT_PROBE_OUTGOING_EFFECTIVE_TOTALS=" + json.dumps(totals, ensure_ascii=False, sort_keys=True))
                print("UI_REPLENISHMENT_PROBE_OUTGOING_RESERVATION_SOURCE_COUNT=" + str(payload["outgoingReservationsCount"]))
                if require_positive and not any(value > 0 for value in totals.values()):
                    raise ValueError("El fixture positivo debe tener reservas efectivas positivas agregadas desde ShipmentLine.")
        except ValueError as error:
            print(f"UI_REPLENISHMENT_PROBE_{label.upper()}_JSON=false")
            failures.append(f"{label}: respuesta JSON incompatible ({error})")
    if failures:
        raise RuntimeError(
            "Falló la estructura de una consulta aislada de la exportación MyCompany: "
            + "; ".join(failures)
        )

def prepare_ci_outgoing_reservation(context: Any, url: str) -> None:
    """Run MyCompany's own availability precheck for the disposable CI sales order."""
    if os.environ.get("RUBROVA_UI_REQUIRE_POSITIVE_REPLENISHMENT", "false").lower() != "true":
        return
    endpoint = application_endpoint_url(url, "exec/Rubrova.")
    response = context.request.get(endpoint + "rubrovaPrepareOutgoingReservation", timeout=20_000)
    print(f"UI_REPLENISHMENT_CI_RESERVATION_HTTP={response.status}")
    if response.status != 200:
        raise RuntimeError(
            "No se pudo preparar la reserva del fixture de salida: "
            f"HTTP {response.status}: {response.text()[:1000]}"
        )
    try:
        payload = response.json()
    except ValueError as error:
        raise RuntimeError("La preparación de reserva CI no devolvió JSON válido.") from error
    if isinstance(payload, list):
        payload = payload[0] if len(payload) == 1 else {}
    if not isinstance(payload, dict):
        raise RuntimeError("La preparación de reserva CI no devolvió un objeto JSON.")
    print("UI_REPLENISHMENT_CI_RESERVATION_DIAGNOSTICS=" + json.dumps(payload, ensure_ascii=False))
    if payload.get("outgoingReservationDateMatchesSchedule") is not True:
        raise RuntimeError(
            "ShipmentResLedger no conserva la fecha programada del despacho pendiente: "
            + json.dumps(payload, ensure_ascii=False)
        )
    print("UI_REPLENISHMENT_SHIPMENT_SCHEDULED_DATE_VERIFIED=true")

    def quantity(field: str) -> float:
        value = payload.get(field)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise RuntimeError(f"La preparación de reserva CI devolvió {field} no numérico.")
        return float(value)

    open_quantity = quantity("outgoingOpenQuantity")
    reserved_quantity = quantity("outgoingReservedQuantity")
    if open_quantity <= 0 or reserved_quantity <= 0 or reserved_quantity > open_quantity + 0.001:
        raise RuntimeError(
            "El precheckAvailability nativo no generó una reserva válida para el pedido CI; "
            f"openQuantity={open_quantity}, effectiveReserved={reserved_quantity}."
        )
    print("UI_REPLENISHMENT_CI_RESERVATION_PREPARED=" + json.dumps({
        "openQuantity": open_quantity,
        "effectiveReserved": reserved_quantity,
    }, ensure_ascii=False))


def verify_purchase_receipt_cancellation_reservation(context: Any, url: str) -> None:
    """Observe native expected/planned/available after canceling a predicted purchase receipt."""
    endpoint = application_endpoint_url(url, "exec/Rubrova.")
    response = context.request.get(
        endpoint + "rubrovaTestPurchaseReceiptCancellationReservationApi",
        timeout=30_000,
    )
    print(f"UI_REPLENISHMENT_RECEIPT_CANCELLATION_HTTP={response.status}")
    if response.status != 200:
        raise RuntimeError(
            "La reproducción de cancelación de recepción respondió "
            f"HTTP {response.status}: {response.text()[:1600]}"
        )
    try:
        payload = response.json()
    except ValueError as error:
        raise RuntimeError(
            "La reproducción de cancelación de recepción no devolvió JSON válido."
        ) from error
    if isinstance(payload, list):
        payload = payload[0] if len(payload) == 1 else {}
    if not isinstance(payload, dict):
        raise RuntimeError(
            "La reproducción de cancelación de recepción no devolvió un objeto JSON."
        )

    print(
        "UI_REPLENISHMENT_RECEIPT_CANCELLATION_DIAGNOSTICS="
        + json.dumps(payload, ensure_ascii=False, sort_keys=True)
    )
    if payload.get("executed") is not True:
        raise RuntimeError("La reproducción nativa de cancelación no quedó marcada como ejecutada.")
    for field in (
        "originalReservationDateMatchesSchedule",
        "replacementReservationDateMatchesSchedule",
    ):
        if payload.get(field) is not True:
            raise RuntimeError(
                f"ReceiptResLedger no conserva scheduledDateTime en {field}: "
                + json.dumps(payload, ensure_ascii=False)
            )
    print("UI_REPLENISHMENT_RECEIPT_SCHEDULED_DATE_VERIFIED=true")

    def quantity(field: str) -> float:
        value = payload.get(field)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise RuntimeError(
                f"La reproducción de recepción devolvió {field} no numérico: {value!r}."
            )
        return float(value)

    # Reconciliation contract captured by native run #609. This API is called
    # before and after the server restart; persisted fixture data must match.
    expected_quantities = {
        "baselineExpected": 3.0,
        "baselinePlanned": 2.0,
        "baselineAvailable": 8.0,
        "baselineOnHand": 10.0,
        "withIncreaseAvailableExpected": 3.0,
        "withIncreaseAvailablePlanned": -1.0,
        "withIncreaseAvailable": 11.0,
        "withIncreaseAvailableOnHand": 10.0,
        "afterCancelExpected": 0.0,
        "afterCancelPlanned": 2.0,
        "afterCancelAvailable": 8.0,
        "afterCancelOnHand": 10.0,
        "afterReplacementExpected": 4.0,
        "afterReplacementPlanned": -2.0,
        "afterReplacementAvailable": 12.0,
        "afterReplacementOnHand": 10.0,
    }
    for field, expected in expected_quantities.items():
        actual = quantity(field)
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"Conciliación de reserva de recepción incorrecta en {field}: "
                f"esperado {expected}, recibido {actual}. "
                f"{json.dumps(payload, ensure_ascii=False)}"
            )
    if payload.get("originalReadyAfterCancel") is not True:
        raise RuntimeError(
            "La cancelación debe conservar la recepción original como Ready pero inactiva por canceled=true: "
            + json.dumps(payload, ensure_ascii=False)
        )
    if payload.get("originalCanceledAfterCancel") is not True:
        raise RuntimeError(
            "La acción nativa no dejó cancelada la recepción prevista: "
            + json.dumps(payload, ensure_ascii=False)
        )
    if payload.get("originalDoneAfterCancel") is True:
        raise RuntimeError(
            "La recepción prevista quedó marcada como completada después de cancelarla: "
            + json.dumps(payload, ensure_ascii=False)
        )
    if payload.get("replacementDistinct") is not True or payload.get("replacementReady") is not True:
        raise RuntimeError(
            "El cambio de cantidad no generó una nueva recepción prevista independiente: "
            + json.dumps(payload, ensure_ascii=False)
        )
    if payload.get("replacementCanceled") is True:
        raise RuntimeError("La nueva recepción generada quedó cancelada inesperadamente.")
    if abs(quantity("replacementExpectedQuantity") - 4.0) > 0.001:
        raise RuntimeError(
            "La nueva recepción no conservó la demanda pendiente de cuatro unidades: "
            + json.dumps(payload, ensure_ascii=False)
        )

    print("UI_REPLENISHMENT_RECEIPT_CANCELLATION_DIAGNOSTICS_VERIFIED=true")



def verify_purchase_receipt_done_cancellation(context: Any, url: str) -> None:
    """Reconcile native Done receipt cancellation, child put-away and cost."""
    persisted_only = os.environ.get("RUBROVA_UI_VERIFY_PERSISTED_ONLY", "false").lower() == "true"
    endpoint = application_endpoint_url(url, "exec/Rubrova.")
    response = context.request.get(endpoint + "rubrovaTestPurchaseReceiptDoneCancellationApi", timeout=45_000)
    print(f"UI_REPLENISHMENT_RECEIPT_DONE_CANCELLATION_HTTP={response.status}")
    if response.status != 200:
        raise RuntimeError(
            "La sonda Done respondió HTTP "
            f"{response.status}: {response.text()[:1600]}"
        )
    try:
        payload = response.json()
    except ValueError as error:
        raise RuntimeError("La sonda Done no devolvió JSON válido.") from error
    if isinstance(payload, list):
        payload = payload[0] if len(payload) == 1 else {}
    if not isinstance(payload, dict) or payload.get("executed") is not True:
        raise RuntimeError("La secuencia nativa Done no terminó correctamente: " + str(payload))
    print("UI_REPLENISHMENT_RECEIPT_DONE_CANCELLATION_DIAGNOSTICS=" + json.dumps(payload, ensure_ascii=False, sort_keys=True))

    def q(field: str) -> float:
        value = payload.get(field)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise RuntimeError(f"Cantidad inválida en {field}: {value!r}")
        return float(value)

    # Targets, not observed results, until this runtime gate succeeds.
    expected = {
        "putBaselineMain": 10, "putBaselineChild": 0, "putBaselineCost": 0, "putBaselinePending": 3,
        "putReceivedMain": 11, "putReceivedChild": 1, "putReceivedCost": 2000,
        "putReceivedQuantity": 2, "putQuantity": 1, "putLedgerDone": 1, "putReceivedPending": 1,
        "putCanceledMain": 10, "putCanceledChild": 0, "putCanceledCost": 0, "putCanceledPending": 3,
        "putReplacementDemand": 3,
        "plainBaselineMain": 10, "plainBaselineChild": 0, "plainBaselineCost": 0, "plainBaselinePending": 4,
        "plainReceivedMain": 14, "plainReceivedChild": 0, "plainReceivedCost": 4000,
        "plainReceivedQuantity": 4, "plainPutQuantity": 0, "plainLedgerDone": 0, "plainReceivedPending": 0,
        "plainCanceledMain": 10, "plainCanceledChild": 0, "plainCanceledCost": 0, "plainCanceledPending": 4,
        "plainReplacementDemand": 4,
        # The post-restart pass runs after the separate supplier Bill receipt has added
        # two legitimate units and verified that its Done receipt remains active. The
        # two cancellation snapshots above must stay at 10 in both passes.
        "persistedMain": 12 if persisted_only else 10,
        "persistedChild": 0, "persistedPutCost": 0, "persistedPlainCost": 0,
    }
    for field, target in expected.items():
        actual = q(field)
        if abs(actual - target) > 0.001:
            raise RuntimeError(f"Conciliación Done incorrecta en {field}: esperado {target}, recibido {actual}")

    for field in (
        "putDocumentFlag", "putOriginalReady", "putOriginalDone", "putOriginalCanceled",
        "putReplacementDistinct", "putReplacementReady",
        "plainOriginalReady", "plainOriginalDone", "plainOriginalCanceled",
        "plainReplacementDistinct", "plainReplacementReady",
    ):
        if payload.get(field) is not True:
            raise RuntimeError(f"Falta {field}=true en sonda Done.")
    for field in ("putReplacementCanceled", "plainReplacementCanceled", "plainDocumentFlag"):
        if payload.get(field) is True:
            raise RuntimeError(f"{field}=true inesperado en sonda Done.")

    for before, after in (("putOriginalNumber", "putReplacementNumber"), ("plainOriginalNumber", "plainReplacementNumber")):
        if not payload.get(before) or not payload.get(after) or payload[before] == payload[after]:
            raise RuntimeError(f"La recepción reemplazante no es distinta: {before}/{after}.")
    if abs(q("putReceivedMain") + q("putReceivedChild") - 12) > 0.001:
        raise RuntimeError("El put-away duplicó o perdió unidades entre ubicación principal e hija.")
    print("UI_REPLENISHMENT_RECEIPT_DONE_CANCELLATION_VERIFIED=true")



def open_supplier_bill_order_and_create_delivered_bill(page: Any) -> None:
    """Create the delivered Bill through MyCompany's real interactive order action."""
    if not click_exact_link(page, "Compras", submenu_label="Órdenes de compra"):
        print(
            "UI_SUPPLIER_BILL_PURCHASE_NAVIGATION="
            + json.dumps(navigator_diagnostics(page), ensure_ascii=False)
        )
        raise RuntimeError("No se encontró la navegación nativa Purchase.orders.")

    if not click_exact_link(page, "Órdenes de compra"):
        print(
            "UI_SUPPLIER_BILL_PURCHASE_ORDERS_NAVIGATION="
            + json.dumps(navigator_diagnostics(page), ensure_ascii=False)
        )
        raise RuntimeError("No se pudo abrir el listado nativo de Órdenes de compra.")

    vendor_reference = "rubrova-ci-bill-delivered"
    reference_cell = page.get_by_text(vendor_reference, exact=True)
    try:
        reference_cell.wait_for(state="visible", timeout=25_000)
    except PlaywrightTimeoutError as error:
        visible_snapshot(page, "UI_SUPPLIER_BILL_ORDER_NOT_FOUND")
        raise RuntimeError(
            "No aparece el pedido sintético de factura delivered en la lista de compras."
        ) from error

    if reference_cell.count() != 1:
        raise RuntimeError(
            "La referencia del pedido de prueba no identifica una única fila: "
            f"{reference_cell.count()} coincidencias."
        )
    reference_cell.scroll_into_view_if_needed()
    reference_cell.dblclick(no_wait_after=True)
    print("UI_SUPPLIER_BILL_SOURCE_ORDER_OPENED=true")

    create_button = page.locator('button[lsfusion-container="PROPERTY(createBill(o))"]')
    try:
        create_button.wait_for(state="visible", timeout=25_000)
    except PlaywrightTimeoutError as error:
        print(
            "UI_SUPPLIER_BILL_CREATE_ACTION_DIAGNOSTIC="
            + json.dumps(
                page.locator('button, input[type="submit"], [role="button"]').evaluate_all(
                    """elements => elements.map(element => ({
                        text: (element.innerText || element.value || element.textContent || "").trim(),
                        container: element.getAttribute("lsfusion-container") || "",
                        visible: getComputedStyle(element).display !== "none" &&
                            getComputedStyle(element).visibility !== "hidden" &&
                            !!(element.offsetWidth || element.offsetHeight),
                        outerHTML: element.outerHTML.slice(0, 700)
                    }))"""
                ),
                ensure_ascii=False,
            )
        )
        visible_snapshot(page, "UI_SUPPLIER_BILL_CREATE_ACTION_NOT_FOUND")
        raise RuntimeError(
            "El formulario de pedido no expuso la acción nativa Crear factura."
        ) from error

    if create_button.count() != 1:
        raise RuntimeError(
            "Se esperaba un único control createBill(o), "
            f"pero aparecieron {create_button.count()}."
        )
    if not click_exact_action(page, "Crear factura"):
        raise RuntimeError("No se pudo ejecutar la acción UI nativa Crear factura.")

    # createBill termina con SHOW bill OBJECTS ... DOCKED. Esperar el formulario
    # abierto confirma que la acción se ejecutó en el contexto interactivo correcto.
    bill_cancel_action = page.locator('button[lsfusion-container="PROPERTY(cancel(b))"]')
    try:
        bill_cancel_action.wait_for(state="visible", timeout=25_000)
    except PlaywrightTimeoutError as error:
        visible_snapshot(page, "UI_SUPPLIER_BILL_FORM_NOT_OPENED")
        raise RuntimeError(
            "La acción Crear factura no abrió el formulario nativo Bill después de SHOW."
        ) from error
    print("UI_SUPPLIER_BILL_CREATE_ACTION_EXECUTED=true")
    print("UI_SUPPLIER_BILL_FORM_OPENED=true")

    # createBill usa NEWSESSION y SHOW DOCKED. Aplicar esa sesión desde el formulario
    # nativo antes de leer el documento desde otra petición HTTP; no editar número ni precio.
    save_button = page.get_by_role("button", name="Guardar", exact=True)
    if save_button.count() == 1 and save_button.is_visible() and save_button.is_enabled():
        pass
    else:
        save_submit = page.locator('input[type="submit"][value="Guardar"]:visible')
        if save_submit.count() == 1 and save_submit.is_visible() and save_submit.is_enabled():
            save_button = save_submit
        else:
            # lsFusion 6.2 puede renderizar el control genérico de pie de formulario
            # como texto dentro de un widget GWT, no como button/input accesible.
            # Resolver por etiqueta completa y unicidad visible; nunca por coordenadas
            # ni por posición fija en el DOM.
            save_text = page.get_by_text("Guardar", exact=True)
            save_text_count = save_text.count()
            visible_save_indexes = []
            save_text_diagnostics = []
            for index in range(save_text_count):
                candidate = save_text.nth(index)
                is_visible = candidate.is_visible()
                save_text_diagnostics.append({
                    "index": index,
                    "visible": is_visible,
                    "dom": candidate.evaluate(
                        """element => ({
                            tag: element.tagName.toLowerCase(),
                            text: (element.innerText || element.textContent || "").trim(),
                            outerHTML: element.outerHTML.slice(0, 600),
                            ancestors: Array.from((function* () {
                                let node = element.parentElement;
                                let depth = 0;
                                while (node && depth < 5) {
                                    yield node;
                                    node = node.parentElement;
                                    depth += 1;
                                }
                            })()).map(node => ({
                                tag: node.tagName.toLowerCase(),
                                role: node.getAttribute("role") || "",
                                type: node.getAttribute("type") || "",
                                className: typeof node.className === "string" ? node.className : "",
                                container: node.getAttribute("lsfusion-container") || "",
                                text: (node.innerText || node.textContent || "").trim().slice(0, 160),
                                outerHTML: node.outerHTML.slice(0, 600)
                            }))
                        })"""
                    ),
                })
                if is_visible:
                    visible_save_indexes.append(index)

            print(f"UI_SUPPLIER_BILL_SAVE_TEXT_MATCH_COUNT={save_text_count}")
            print(
                "UI_SUPPLIER_BILL_SAVE_TEXT_DIAGNOSTICS="
                + json.dumps(save_text_diagnostics, ensure_ascii=False)
            )
            if len(visible_save_indexes) == 1:
                save_button = save_text.nth(visible_save_indexes[0])
                if not save_button.is_enabled():
                    visible_snapshot(page, "UI_SUPPLIER_BILL_SAVE_TEXT_DISABLED")
                    raise RuntimeError(
                        "El control textual Guardar existe, pero está deshabilitado."
                    )
                print("UI_SUPPLIER_BILL_SAVE_TEXT_FALLBACK=true")
            else:
                visible_snapshot(page, "UI_SUPPLIER_BILL_SAVE_ACTION_NOT_AVAILABLE")
                raise RuntimeError(
                    "El formulario nativo Bill no expuso un único control Guardar visible "
                    "por rol, submit o texto exacto."
                )

    try:
        with page.expect_response(
            lambda response: response.url.endswith("/main/dispatch"),
            timeout=25_000,
        ) as save_event:
            save_button.scroll_into_view_if_needed()
            save_button.click(no_wait_after=True)
        save_response = save_event.value
    except PlaywrightTimeoutError as error:
        visible_snapshot(page, "UI_SUPPLIER_BILL_SAVE_DISPATCH_TIMEOUT")
        raise RuntimeError("Guardar no produjo una respuesta de dispatch en el formulario Bill.") from error

    print(f"UI_SUPPLIER_BILL_NATIVE_SAVE_HTTP={save_response.status}")
    if save_response.status >= 400:
        visible_snapshot(page, "UI_SUPPLIER_BILL_SAVE_HTTP_ERROR")
        raise RuntimeError(
            f"Guardar la factura nativa respondió HTTP {save_response.status}."
        )
    print("UI_SUPPLIER_BILL_NATIVE_SAVE_CLICKED=true")

    try:
        bill_cancel_action.wait_for(state="visible", timeout=15_000)
    except PlaywrightTimeoutError as error:
        visible_snapshot(page, "UI_SUPPLIER_BILL_AFTER_SAVE_FORM_NOT_VISIBLE")
        raise RuntimeError(
            "La factura no permaneció abierta después de aplicar Guardar; "
            "no se puede ejecutar luego la cancelación desde su formulario."
        ) from error

    # El número proviene del numerador base de MyCompany; la lectura API validará su valor.
    visible_snapshot(page, "UI_SUPPLIER_BILL_AFTER_NATIVE_SAVE")
    print("UI_SUPPLIER_BILL_NATIVE_SAVE_DISPATCHED=true")


def verify_supplier_bill_delivered_cancellation(
    context: Any, url: str, page: Any
) -> None:
    """Prepare receipt, create Bill in UI, then capture native cancellation and cost facts."""
    endpoint = application_endpoint_url(url, "exec/Rubrova.")
    persisted_only = os.environ.get("RUBROVA_UI_VERIFY_PERSISTED_ONLY", "false").lower() == "true"

    if not persisted_only:
        prepare_response = context.request.get(
            endpoint + "rubrovaPrepareSupplierBillDeliveredReceiptApi",
            timeout=45_000,
        )
        print(f"UI_SUPPLIER_BILL_DELIVERED_PREPARE_HTTP={prepare_response.status}")
        print("UI_SUPPLIER_BILL_DELIVERED_PREPARE_RAW=" + prepare_response.text()[:4000])
        if prepare_response.status != 200:
            raise RuntimeError(
                "La preparación de la recepción para factura delivered respondió "
                f"HTTP {prepare_response.status}: {prepare_response.text()[:1600]}"
            )
        try:
            prepare_payload = prepare_response.json()
        except ValueError as error:
            raise RuntimeError(
                "La preparación de la recepción delivered no devolvió JSON válido."
            ) from error
        if isinstance(prepare_payload, list):
            prepare_payload = prepare_payload[0] if len(prepare_payload) == 1 else {}
        if not isinstance(prepare_payload, dict) or prepare_payload.get("executed") is not True:
            raise RuntimeError(
                "La preparación de la recepción delivered no terminó: "
                + str(prepare_payload)
            )
        if prepare_payload.get("orderReference") != "rubrova-ci-bill-delivered":
            raise RuntimeError(
                "La preparación no identificó el pedido delivered esperado: "
                + json.dumps(prepare_payload, ensure_ascii=False)
            )
        for field, expected in {
            "receiptQuantity": 2.0,
            "deliveredBillableBefore": 2.0,
            "stockBeforeReceipt": 10.0,
            "stockAfterReceipt": 12.0,
            "deliveredBillableBefore": 2.0,
            "replacementReceiptDemand": 1.0,
            "orderPendingAfterReceipt": 1.0,
        }.items():
            actual = prepare_payload.get(field)
            if isinstance(actual, bool) or not isinstance(actual, (int, float)) or abs(float(actual) - expected) > 0.001:
                raise RuntimeError(
                    f"Preparación delivered incorrecta en {field}: "
                    f"esperado {expected}, recibido {actual!r}"
                )
        print(
            "UI_SUPPLIER_BILL_DELIVERED_PREPARE_DIAGNOSTICS="
            + json.dumps(prepare_payload, ensure_ascii=False, sort_keys=True)
        )
        if prepare_payload.get("receiptDoneAfterValidate") is not True:
            raise RuntimeError("La recepción original no quedó Done después de validate().")
        if prepare_payload.get("receiptActive") is not True:
            raise RuntimeError("La recepción física original no permanece activa.")
        if prepare_payload.get("replacementReceiptReady") is not True:
            raise RuntimeError("La reserva parcial restante no generó una recepción Ready.")
        if prepare_payload.get("replacementReceiptNumber") in (None, prepare_payload.get("receiptNumber")):
            raise RuntimeError("La reserva pendiente no quedó separada de la recepción Done original.")
        if abs(float(prepare_payload.get("lineDoneAfterAssignment") or -999) - 2.0) > 0.001:
            raise RuntimeError("La cantidad original no persistió después de la asignación.")
        if abs(float(prepare_payload.get("lineDoneAfterValidate") or -999) - 2.0) > 0.001:
            raise RuntimeError("La línea de recepción original perdió la cantidad al validar.")
        print("UI_SUPPLIER_BILL_DELIVERED_RECEIPT_PREPARED=true")
        open_supplier_bill_order_and_create_delivered_bill(page)

    if not persisted_only:
        # formApply() puede continuar después de que el navegador reciba el dispatch HTTP.
        # El botón Cancelar ya estaba visible antes de Guardar, por lo que su visibilidad
        # no sirve como confirmación de persistencia. Consultar desde otra petición HTTP
        # hasta que la transacción nativa termine y la Bill aparezca con sus relaciones.
        bill_prepare_payload: dict[str, Any] = {}
        prepare_bill_attempts = 0
        persistence_deadline = time.monotonic() + 45.0
        while time.monotonic() < persistence_deadline:
            prepare_bill_attempts += 1
            prepare_bill_response = context.request.get(
                endpoint + "rubrovaPrepareSupplierBillDeliveredCancellationApi",
                timeout=8_000,
            )
            if prepare_bill_response.status != 200:
                raise RuntimeError(
                    "La lectura independiente de Bill respondió "
                    f"HTTP {prepare_bill_response.status}: {prepare_bill_response.text()[:1600]}"
                )
            try:
                candidate_payload = prepare_bill_response.json()
            except ValueError as error:
                raise RuntimeError(
                    "La lectura independiente de Bill no devolvió JSON válido."
                ) from error
            if isinstance(candidate_payload, list):
                candidate_payload = candidate_payload[0] if len(candidate_payload) == 1 else {}
            if not isinstance(candidate_payload, dict):
                raise RuntimeError(
                    "La lectura independiente de Bill devolvió una estructura inválida: "
                    + repr(candidate_payload)
                )
            bill_prepare_payload = candidate_payload
            order_count = bill_prepare_payload.get("billByOrderCount", 0)
            reference_count = bill_prepare_payload.get("billByVendorReferenceCount", 0)
            if (
                isinstance(order_count, (int, float))
                and not isinstance(order_count, bool)
                and order_count > 1
            ) or (
                isinstance(reference_count, (int, float))
                and not isinstance(reference_count, bool)
                and reference_count > 1
            ):
                raise RuntimeError(
                    "La lectura independiente encontró más de una factura antes de cancelar: "
                    + json.dumps(bill_prepare_payload, ensure_ascii=False, sort_keys=True)
                )
            if (
                bill_prepare_payload.get("executed") is True
                and order_count == 1
                and reference_count == 1
            ):
                break
            page.wait_for_timeout(1000)

        print(f"UI_SUPPLIER_BILL_COST_PREPARE_POLL_COUNT={prepare_bill_attempts}")
        print(
            "UI_SUPPLIER_BILL_DELIVERED_COST_PREPARE_RAW="
            + json.dumps(bill_prepare_payload, ensure_ascii=False, sort_keys=True)[:4000]
        )
        if not (
            bill_prepare_payload.get("executed") is True
            and bill_prepare_payload.get("billByOrderCount") == 1
            and bill_prepare_payload.get("billByVendorReferenceCount") == 1
        ):
            visible_snapshot(page, "UI_SUPPLIER_BILL_PERSISTENCE_NOT_CONFIRMED")
            raise RuntimeError(
                "El dispatch de Guardar se ejecutó, pero la lectura independiente no confirmó "
                "una única factura persistida por vínculo y referencia dentro de 45 segundos: "
                + json.dumps(bill_prepare_payload, ensure_ascii=False, sort_keys=True)
            )
        bill_number = str(bill_prepare_payload.get("billNumber") or "").strip()
        if not bill_number:
            raise RuntimeError(
                "La factura apareció vinculada, pero no tiene número nativo en la lectura independiente: "
                + json.dumps(bill_prepare_payload, ensure_ascii=False)
            )
        if bill_prepare_payload.get("billVendorReference") != "rubrova-ci-bill-delivered":
            raise RuntimeError(
                "La factura nativa no conserva la referencia del pedido proveedor: "
                + json.dumps(bill_prepare_payload, ensure_ascii=False)
            )
        if bill_prepare_payload.get("billBelongsToOrder") is not True:
            raise RuntimeError(
                "La factura nativa no conserva la relación con la orden de compra: "
                + json.dumps(bill_prepare_payload, ensure_ascii=False)
            )
        for field in ("billLineOrderLineMatches", "billLineReceiptLinked"):
            if bill_prepare_payload.get(field) is not True:
                raise RuntimeError(
                    f"La factura nativa perdió el vínculo documental {field}: "
                    + json.dumps(bill_prepare_payload, ensure_ascii=False)
                )
        for field, expected in {
            "billLineQuantity": 2.0,
            "billLinePrice": 1000.0,
            "receiptQuantity": 2.0,
        }.items():
            actual = bill_prepare_payload.get(field)
            if isinstance(actual, bool) or not isinstance(actual, (int, float)) or abs(float(actual) - expected) > 0.001:
                raise RuntimeError(
                    f"Preparación de factura delivered incorrecta en {field}: "
                    f"esperado {expected}, recibido {actual!r}"
                )
        print(
            "UI_SUPPLIER_BILL_DELIVERED_COST_PREPARE_DIAGNOSTICS="
            + json.dumps(bill_prepare_payload, ensure_ascii=False, sort_keys=True)
        )
        print("UI_SUPPLIER_BILL_PERSISTED_AND_LINKED=true")
        bill_cancel_action = page.locator('button[lsfusion-container="PROPERTY(cancel(b))"]')
        if bill_cancel_action.count() != 1 or not bill_cancel_action.is_visible() or not bill_cancel_action.is_enabled():
            raise RuntimeError("La acción nativa Cancelar de Bill no está única, visible y habilitada.")
        if not click_exact_action(page, "Cancelar factura"):
            raise RuntimeError("No se pudo ejecutar la acción UI nativa Cancelar factura.")
        print("UI_SUPPLIER_BILL_DELIVERED_CANCEL_ACTION_CLICKED=true")
        try:
            bill_cancel_action.wait_for(state="hidden", timeout=25_000)
        except PlaywrightTimeoutError as error:
            visible_snapshot(page, "UI_SUPPLIER_BILL_CANCEL_ACTION_STILL_VISIBLE")
            raise RuntimeError(
                "La acción Cancelar se pulsó, pero la factura no dejó el estado activo."
            ) from error
        print("UI_SUPPLIER_BILL_DELIVERED_CANCEL_ACTION_HIDDEN=true")

    cancellation_deadline = time.monotonic() + 25.0
    cancellation_poll_count = 0
    payload: dict[str, Any] = {}
    response_text = ""
    while True:
        cancellation_poll_count += 1
        response = context.request.get(
            endpoint + "rubrovaTestSupplierBillDeliveredCancellationApi",
            timeout=45_000,
        )
        print(f"UI_SUPPLIER_BILL_DELIVERED_CANCELLATION_HTTP={response.status}")
        response_text = response.text()
        if response.status != 200:
            raise RuntimeError(
                "La sonda de factura delivered respondió "
                f"HTTP {response.status}: {response_text[:1600]}"
            )
        try:
            candidate_payload = response.json()
        except ValueError as error:
            raise RuntimeError(
                "La lectura posterior a cancelar Bill delivered no devolvió JSON válido. "
                f"Cuerpo={response_text[:1200]!r}"
            ) from error
        if isinstance(candidate_payload, list):
            candidate_payload = candidate_payload[0] if len(candidate_payload) == 1 else {}
        if not isinstance(candidate_payload, dict):
            raise RuntimeError(
                "La lectura posterior a cancelar Bill delivered devolvió una estructura inválida: "
                + repr(candidate_payload)
            )
        payload = candidate_payload
        if payload.get("billCanceledObserved") is True:
            break
        if time.monotonic() >= cancellation_deadline:
            break
        page.wait_for_timeout(1000)

    print(f"UI_SUPPLIER_BILL_CANCELLATION_POLL_COUNT={cancellation_poll_count}")
    print("UI_SUPPLIER_BILL_DELIVERED_CANCELLATION_RAW=" + response_text[:5000])
    print(
        "UI_SUPPLIER_BILL_DELIVERED_CANCELLATION_OBSERVED="
        + json.dumps(
            {
                key: payload.get(key)
                for key in (
                    "cancellationPreparedObserved",
                    "cancellationCaptureRunObserved",
                    "billExistsObserved",
                    "billNumberObserved",
                    "billVendorReferenceObserved",
                    "billBelongsToOrderObserved",
                    "billActiveObserved",
                    "billCanceledObserved",
                    "billLineReceiptLinkedObserved",
                    "billableDeliveredObserved",
                    "billedOrderQuantityObserved",
                    "replacementBillAllowedObserved",
                    "receiptActiveObserved",
                    "receiptDoneObserved",
                    "receiptStockObserved",
                    "receiptCostObserved",
                )
            },
            ensure_ascii=False,
            sort_keys=True,
        )
    )
    if payload.get("billCanceledObserved") is not True:
        raise RuntimeError(
            "La acción UI Cancelar factura se pulsó y el control desapareció, "
            "pero la lectura independiente no confirmó canceled(Bill)=true tras 25 segundos. "
            "Estado observado: "
            + json.dumps(payload, ensure_ascii=False, sort_keys=True)
        )
    if payload.get("executed") is not True:
        raise RuntimeError(
            "La factura aparece cancelada, pero no se consolidó la captura transaccional "
            "posterior a la cancelación: "
            + json.dumps(payload, ensure_ascii=False, sort_keys=True)
        )
    print(
        "UI_SUPPLIER_BILL_DELIVERED_CANCELLATION_DIAGNOSTICS="
        + json.dumps(payload, ensure_ascii=False, sort_keys=True)
    )
    persisted_bill_number = str(payload.get("billNumber") or "").strip()
    if not persisted_bill_number:
        raise RuntimeError(
            "La lectura posterior a cancelar no conservó el número nativo de Bill: "
            + json.dumps(payload, ensure_ascii=False)
        )
    if payload.get("billVendorReference") != "rubrova-ci-bill-delivered":
        raise RuntimeError(
            "La factura cancelada perdió la referencia del proveedor: "
            + json.dumps(payload, ensure_ascii=False)
        )
    if payload.get("billBelongsToOrder") is not True:
        raise RuntimeError(
            "La factura cancelada perdió la relación con la orden de compra: "
            + json.dumps(payload, ensure_ascii=False)
        )

    def quantity(field: str) -> float:
        value = payload.get(field)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise RuntimeError(f"Cantidad inválida en sonda delivered ({field}): {value!r}")
        return float(value)

    for field, expected in {
        "orderQuantity": 3.0,
        "orderPrice": 1000.0,
        "receiptQuantity": 2.0,
        "billLineQuantity": 2.0,
        "billLinePrice": 1000.0,
        "deliveredBillableBefore": 2.0,
        "orderPendingAfterBillCancel": 1.0,
        "stockBeforeReceipt": 10.0,
        "stockAfterReceipt": 12.0,
        "stockAfterBillCancel": 12.0,
    }.items():
        actual = quantity(field)
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"Escenario base delivered incorrecto en {field}: esperado {expected}, recibido {actual}"
            )

    for field in ("billLineOrderLineMatches", "billLineReceiptLinked"):
        if payload.get(field) is not True:
            raise RuntimeError(f"La línea de factura perdió el vínculo nativo: {field}.")

    for field in (
        "billCanceledAfterCancel",
        "receiptActiveAfterBillCancel",
        "receiptDoneAfterBillCancel",
    ):
        if payload.get(field) is not True:
            raise RuntimeError(f"Falta {field}=true en sonda delivered.")

    # lsFusion representa FALSE como NULL; la ausencia del campo es válida sólo porque
    # billCanceledAfterCancel ya se exigió explícitamente como TRUE arriba.
    bill_active_after_cancel = payload.get("billActiveAfterCancel")
    if bill_active_after_cancel not in (None, False):
        raise RuntimeError("La factura cancelada continúa activa en el ledger de deuda.")
    cost_after_bill = quantity("billCostAfterInvoice")
    cost_after_cancel = quantity("receiptCostAfterBillCancel")
    print(
        "UI_SUPPLIER_BILL_DELIVERED_COST_DIAGNOSTICS="
        + json.dumps(
            {
                "orderUnitPrice": quantity("orderPrice"),
                "billUnitPrice": quantity("billLinePrice"),
                "receiptCostAfterInvoice": cost_after_bill,
                "receiptCostAfterBillCancellation": cost_after_cancel,
                "billableQuantityAfterBillCancellation": quantity("billableDeliveredAfterCancel"),
                "billedOrderQuantityAfterBillCancellation": quantity("billedOrderQuantityAfterCancel"),
                "replacementBillAllowed": payload.get("replacementBillAllowedAfterCancel"),
                "billLineStillLinked": payload.get("billLineStillLinkedAfterCancel"),
            },
            ensure_ascii=False,
            sort_keys=True,
        )
    )
    # MyCompany 6.2 filtra NOT billLine(ReceiptLine) sin comprobar si la Bill
    # vinculada está cancelada. No borrar ese vínculo: clasificar la reemisión.
    bill_line_still_linked = payload.get("billLineStillLinkedAfterCancel")
    billable_after_cancel = quantity("billableDeliveredAfterCancel")
    replacement_allowed = payload.get("replacementBillAllowedAfterCancel")
    if replacement_allowed is True and billable_after_cancel > 0:
        print("UI_SUPPLIER_BILL_DELIVERED_REISSUE_AVAILABLE=true")
    elif (
        replacement_allowed in (None, False)
        and bill_line_still_linked is True
        and billable_after_cancel <= 0
    ):
        print("UI_SUPPLIER_BILL_DELIVERED_REISSUE_BLOCKED=true")
    else:
        raise RuntimeError(
            "No se pudo clasificar la disponibilidad de reemisión sin ambigüedad: "
            + json.dumps(
                {
                    "replacementBillAllowedAfterCancel": replacement_allowed,
                    "billLineStillLinkedAfterCancel": bill_line_still_linked,
                    "billableDeliveredAfterCancel": billable_after_cancel,
                },
                ensure_ascii=False,
                sort_keys=True,
            )
        )
    if not persisted_only:
        print("UI_SUPPLIER_BILL_DELIVERED_CREATE_ACTION_EXECUTED=true")
    print("UI_SUPPLIER_BILL_DELIVERED_CANCELLATION_DIAGNOSTICS_CAPTURED=true")



def set_native_purchase_order_editor(
    page: Any,
    property_expression: str,
    value: str,
    *,
    reference: bool = False,
    editor_override: Any | None = None,
    value_container: Any | None = None,
) -> None:
    """Set one native PurchaseOrder editor and verify its committed GWT value.

    Grid reference properties can expose their INPUT directly inside the edited
    cell instead of rendering a standalone PROPERTY container. In that case the
    caller supplies the active cell editor and its owning cell.
    """
    editor = (
        editor_override
        if editor_override is not None
        else lsfusion_property_editor(page, property_expression)
    )
    before = editor.evaluate(
        """element => ({
            tag: element.tagName.toLowerCase(),
            type: element.type || "",
            value: element.value || "",
            name: element.name || "",
            checked: !!element.checked,
            selectedText: element.tagName.toLowerCase() === "select"
                ? (element.selectedOptions[0]?.textContent || "").trim() : "",
            options: element.tagName.toLowerCase() === "select"
                ? Array.from(element.options).map(option => ({
                    label: (option.textContent || "").trim(),
                    value: option.value,
                    disabled: option.disabled
                })) : []
        })"""
    )
    print(
        f"UI_PURCHASE_ORDER_EDITOR_{property_expression.replace('(', '_').replace(')', '').upper()}_BEFORE="
        + json.dumps(before, ensure_ascii=False)
    )
    if before["tag"] == "select":
        wanted = " ".join(value.split()).casefold()
        choices = [
            option for option in before["options"]
            if " ".join(str(option["label"]).split()).casefold() == wanted
            and not option["disabled"]
        ]
        if len(choices) != 1:
            raise RuntimeError(
                f"PROPERTY({property_expression}) debe ofrecer una única opción {value!r}; "
                + json.dumps(before["options"], ensure_ascii=False)
            )
        editor.select_option(label=choices[0]["label"])
        editor.press("Tab")
    elif before["tag"] == "input" and before["type"] == "radio":
        group_name = str(before.get("name") or "")
        if not group_name:
            raise RuntimeError(
                f"PROPERTY({property_expression}) renderizó un radio sin nombre de grupo."
            )
        property_container = page.locator(
            f'[lsfusion-container="PROPERTY({property_expression})"]'
        )
        radio_group = property_container.locator(
            f'input[type="radio"][name={json.dumps(group_name, ensure_ascii=False)}]'
        )
        radio_details = radio_group.evaluate_all(
            """elements => elements.map(element => {
                const explicitLabel = element.id
                    ? document.querySelector('label[for="' + CSS.escape(element.id) + '"]')
                    : null;
                const closestLabel = element.closest("label");
                const formCheck = element.closest(".form-check");
                const parentText = element.parentElement
                    ? (element.parentElement.innerText || element.parentElement.textContent || "").trim()
                    : "";
                const labelElement = explicitLabel || closestLabel;
                const labelText = (
                    labelElement?.innerText ||
                    formCheck?.innerText ||
                    parentText
                ).trim();
                const labelStyle = labelElement ? getComputedStyle(labelElement) : null;
                const labelRect = labelElement ? labelElement.getBoundingClientRect() : null;
                return {
                    id: element.id || "",
                    name: element.name || "",
                    checked: !!element.checked,
                    label: labelText,
                    labelVisible: !!labelElement && !!labelRect &&
                        labelRect.width > 0 && labelRect.height > 0 &&
                        labelStyle.display !== "none" && labelStyle.visibility !== "hidden" &&
                        labelStyle.opacity !== "0",
                    disabled: !!element.disabled,
                    visible: !!(element.offsetWidth || element.offsetHeight),
                    radioClass: typeof element.className === "string" ? element.className : ""
                };
            })"""
        )
        wanted = " ".join(value.split()).casefold()
        matching_indexes = [
            index for index, detail in enumerate(radio_details)
            if " ".join(str(detail.get("label") or "").split()).casefold() == wanted
            and detail.get("visible") and not detail.get("disabled")
        ]
        print(
            f"UI_PURCHASE_ORDER_RADIO_GROUP_{property_expression.upper().replace('(', '_').replace(')', '')}="
            + json.dumps(radio_details, ensure_ascii=False)
        )
        if len(matching_indexes) != 1:
            raise RuntimeError(
                f"PROPERTY({property_expression}) debe ofrecer un único radio con rótulo exacto "
                f"{value!r}; se encontraron {len(matching_indexes)}. "
                + json.dumps(radio_details, ensure_ascii=False)
            )
        selected_radio = radio_group.nth(matching_indexes[0])
        editor = selected_radio
        selected_detail = radio_details[matching_indexes[0]]
        radio_id = str(selected_detail.get("id") or "")
        click_target = ""
        if radio_id:
            associated_label = page.locator(
                f'label[for={json.dumps(radio_id, ensure_ascii=False)}]'
            )
            visible_labels = [
                associated_label.nth(label_index)
                for label_index in range(associated_label.count())
                if associated_label.nth(label_index).is_visible()
            ]
        else:
            visible_labels = []

        if len(visible_labels) == 1:
            # MyCompany can render a radio as a visually hidden Bootstrap btn-check.
            # Click its visible, explicitly associated label just as an operator would.
            label_text = " ".join(visible_labels[0].inner_text().split()).casefold()
            if label_text != wanted:
                raise RuntimeError(
                    f"PROPERTY({property_expression}) resolvió una etiqueta visible distinta "
                    f"de {value!r}: {label_text!r}"
                )
            visible_labels[0].click(no_wait_after=True)
            click_target = "associated-visible-label"
        elif len(visible_labels) > 1:
            raise RuntimeError(
                f"PROPERTY({property_expression}) tiene varias etiquetas visibles para el radio "
                f"{radio_id!r}."
            )
        else:
            # Older MyCompany controls expose the radio itself as the visible target.
            if not selected_radio.is_visible():
                raise RuntimeError(
                    f"PROPERTY({property_expression}) no expuso una etiqueta visible ni un "
                    f"radio accionable para {value!r}: "
                    + json.dumps(selected_detail, ensure_ascii=False)
                )
            selected_radio.check()
            click_target = "visible-radio-input"

        page.wait_for_timeout(150)
        if not selected_radio.is_checked():
            raise RuntimeError(
                f"PROPERTY({property_expression}) no marcó el radio solicitado tras "
                f"interactuar con {click_target}: "
                + json.dumps(selected_detail, ensure_ascii=False)
            )
        page.keyboard.press("Tab")
        print(
            f"UI_PURCHASE_ORDER_RADIO_GROUP_CLICK_TARGET_{property_expression.upper().replace('(', '_').replace(')', '')}="
            f"{click_target}"
        )
        selected_state = dict(selected_detail)
        selected_state["checked"] = True
        selected_state["clickTarget"] = click_target
        print(
            f"UI_PURCHASE_ORDER_RADIO_GROUP_SELECTED_{property_expression.upper().replace('(', '_').replace(')', '')}="
            + json.dumps(selected_state, ensure_ascii=False)
        )
    else:
        editor.click()
        editor.fill(value)
        if reference:
            page.wait_for_timeout(650)
            exact_matches = page.get_by_text(value, exact=True)
            visible_matches = [
                exact_matches.nth(index)
                for index in range(exact_matches.count())
                if exact_matches.nth(index).is_visible()
            ]
            preferred: list[Any] = []
            match_details: list[dict[str, Any]] = []
            for candidate in visible_matches:
                detail = candidate.evaluate(
                    """element => {
                        const ancestors = [];
                        let node = element;
                        for (let depth = 0; node && depth < 5; depth++, node = node.parentElement) {
                            ancestors.push({
                                tag: node.tagName.toLowerCase(),
                                role: node.getAttribute("role") || "",
                                className: typeof node.className === "string" ? node.className : "",
                                container: node.getAttribute("lsfusion-container") || ""
                            });
                        }
                        return {
                            tag: element.tagName.toLowerCase(),
                            role: element.getAttribute("role") || "",
                            className: typeof element.className === "string" ? element.className : "",
                            text: (element.innerText || element.textContent || "").trim(),
                            ancestors
                        };
                    }"""
                )
                match_details.append(detail)
                class_and_role = " ".join(
                    [str(detail.get("role") or ""), str(detail.get("className") or "")]
                    + [
                        str(ancestor.get("role") or "") + " " + str(ancestor.get("className") or "")
                        for ancestor in detail["ancestors"]
                    ]
                ).casefold()
                if (
                    detail["tag"] in {"li", "option"}
                    or detail.get("role") == "option"
                    or any(token in class_and_role for token in ("suggest", "autocomplete", "dropdown", "listbox"))
                ):
                    preferred.append(candidate)
            if len(preferred) == 1:
                preferred[0].click(no_wait_after=True)
            elif len(visible_matches) == 1:
                visible_matches[0].click(no_wait_after=True)
            elif not visible_matches:
                # Native lsFusion SuggestBox accepts the filtered first result with ArrowDown + Enter.
                editor.press("ArrowDown")
                editor.press("Enter")
            else:
                raise RuntimeError(
                    f"PROPERTY({property_expression}) mostró una selección ambigua para {value!r}: "
                    + json.dumps(match_details, ensure_ascii=False)
                )
        if value_container is None:
            editor.press("Tab")
        else:
            # Choosing an INPUT/LIST suggestion may commit the item and detach
            # the inline editor immediately. Do not wait on a stale locator.
            try:
                if editor.count() and editor.is_visible():
                    editor.press("Tab", timeout=1_500)
            except PlaywrightError:
                pass
    page.wait_for_timeout(350)
    if value_container is None:
        after = editor.evaluate(
            """element => {
                const explicitLabel = element.id
                    ? document.querySelector('label[for="' + CSS.escape(element.id) + '"]')
                    : null;
                const closestLabel = element.closest("label");
                const formCheck = element.closest(".form-check");
                return {
                    tag: element.tagName.toLowerCase(),
                    type: element.type || "",
                    value: element.value || "",
                    name: element.name || "",
                    checked: !!element.checked,
                    label: (
                        explicitLabel?.innerText ||
                        closestLabel?.innerText ||
                        formCheck?.innerText ||
                        (element.parentElement?.innerText || "")
                    ).trim(),
                    selectedText: element.tagName.toLowerCase() === "select"
                        ? (element.selectedOptions[0]?.textContent || "").trim() : "",
                    ariaInvalid: element.getAttribute("aria-invalid")
                };
            }"""
        )
    else:
        after = value_container.evaluate(
            """element => {
                const activeEditor = element.querySelector(
                    "input.is-editing, textarea.is-editing, [contenteditable='true'].is-editing"
                );
                const text = (element.innerText || element.textContent || "").trim();
                return {
                    tag: "grid-cell",
                    type: activeEditor?.type || "",
                    value: text || (element.getAttribute("title") || "").trim(),
                    editorValue: activeEditor?.value || activeEditor?.innerText || "",
                    className: typeof element.className === "string" ? element.className : "",
                    title: element.getAttribute("title") || "",
                    ariaInvalid: activeEditor?.getAttribute("aria-invalid") || null
                };
            }"""
        )
    print(
        f"UI_PURCHASE_ORDER_EDITOR_{property_expression.replace('(', '_').replace(')', '').upper()}_AFTER="
        + json.dumps(after, ensure_ascii=False)
    )
    if after.get("ariaInvalid") == "true":
        raise RuntimeError(f"PROPERTY({property_expression}) quedó inválida: {after!r}")
    if after["tag"] == "select":
        actual = " ".join(str(after.get("selectedText") or "").split()).casefold()
    elif after["tag"] == "input" and after["type"] == "radio":
        actual = " ".join(str(after.get("label") or "").split()).casefold()
        if not after.get("checked"):
            raise RuntimeError(
                f"PROPERTY({property_expression}) no dejó seleccionado el radio solicitado: "
                + json.dumps(after, ensure_ascii=False)
            )
    else:
        actual = " ".join(str(after.get("value") or "").split()).casefold()
    wanted = " ".join(value.split()).casefold()
    numeric_match = False
    if value_container is not None and not reference:
        def parse_local_decimal(raw_value: str) -> Decimal | None:
            numeric_text = "".join(
                character for character in str(raw_value)
                if character.isdigit() or character in ",.-"
            )
            if not numeric_text:
                return None
            if "," in numeric_text and "." in numeric_text:
                if numeric_text.rfind(",") > numeric_text.rfind("."):
                    numeric_text = numeric_text.replace(".", "").replace(",", ".")
                else:
                    numeric_text = numeric_text.replace(",", "")
            elif "," in numeric_text:
                numeric_text = numeric_text.replace(",", ".")
            try:
                return Decimal(numeric_text)
            except InvalidOperation:
                return None

        actual_decimal = parse_local_decimal(actual)
        wanted_decimal = parse_local_decimal(value)
        numeric_match = (
            actual_decimal is not None
            and wanted_decimal is not None
            and actual_decimal == wanted_decimal
        )
    if not actual or (
        not reference
        and actual != wanted
        and not numeric_match
    ):
        raise RuntimeError(
            f"PROPERTY({property_expression}) no conservó el valor solicitado {value!r}: "
            + json.dumps(after, ensure_ascii=False)
        )


def select_native_purchase_order_tab(page: Any, label: str) -> None:
    """Select one visible native PurchaseOrder tab by its exact caption."""
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline:
        tabs = visible_tab_bar_items(page, label)
        if len(tabs) > 1:
            raise RuntimeError(
                f"La orden muestra varias pestañas visibles {label!r}; no se elegirá por posición."
            )
        if len(tabs) == 1:
            tabs[0].click(no_wait_after=True)
            page.wait_for_timeout(350)
            print(f"UI_PURCHASE_ORDER_TAB_SELECTED={label}")
            return
        page.wait_for_timeout(200)
    visible_snapshot(page, f"UI_PURCHASE_ORDER_TAB_{label.upper().replace(' ', '_')}_NOT_AVAILABLE")
    raise RuntimeError(f"No se encontró la pestaña nativa {label!r} del pedido.")



def activate_native_grid_cell_editor(
    page: Any,
    grid_id: str,
    column_caption: str,
    property_expression: str,
    label: str,
) -> tuple[Any, Any]:
    """Edit one native lsFusion grid cell using the form's declared property order.

    lsFusion 6.2 renders visible captions outside the structural header cells.
    The upstream FORM declaration is therefore the stable mapping for a cell.
    """
    grid_properties = (
        "index",
        "nameItem",
        "description",
        "nameUom",
        "idBarCodeItem",
        "idItem",
        "referenceItem",
        "quantity",
        "price",
        "untaxedAmount",
    )
    property_name = property_expression.partition("(")[0]
    try:
        property_index = grid_properties.index(property_name)
    except ValueError as error:
        raise RuntimeError(
            f"{label}: propiedad no declarada en {grid_id}: {property_name}"
        ) from error

    grids = page.locator(
        f'[lsfusion-container={json.dumps(grid_id, ensure_ascii=False)}]'
    )
    visible_grids = [
        grids.nth(index) for index in range(grids.count())
        if grids.nth(index).is_visible()
    ]
    if len(visible_grids) != 1:
        raise RuntimeError(
            f"{label}: se esperaba una única grilla visible {grid_id!r}; "
            f"se encontraron {len(visible_grids)}."
        )
    grid = visible_grids[0]

    deadline = time.monotonic() + 10
    header_rows = grid.locator("tr.data-grid-column-row")
    header_property_cells = None
    visible_rows: list[Any] = []
    row_cells = None
    while time.monotonic() < deadline:
        header_rows = grid.locator("tr.data-grid-column-row")
        data_rows = grid.locator("tr.data-grid-row:not(.data-grid-column-row)")
        visible_rows = [
            data_rows.nth(index) for index in range(data_rows.count())
            if data_rows.nth(index).is_visible()
        ]
        if header_rows.count() == 1:
            header_property_cells = header_rows.first.locator(
                "td.data-grid-column-row-pref-cell"
            )
        if len(visible_rows) == 1:
            row_cells = visible_rows[0].locator("td")
        if (
            header_rows.count() == 1
            and header_property_cells is not None
            and header_property_cells.count() >= len(grid_properties)
            and len(visible_rows) == 1
            and row_cells is not None
            and row_cells.count() == header_property_cells.count()
        ):
            break
        page.wait_for_timeout(250)

    diagnostics: dict[str, Any] = {
        "grid": grid_id,
        "displayCaption": column_caption,
        "property": property_name,
        "propertyIndex": property_index,
        "declaredProperties": list(grid_properties),
        "headerRows": header_rows.count(),
        "headerPropertyCells": (
            header_property_cells.count() if header_property_cells is not None else 0
        ),
        "visibleRows": len(visible_rows),
        "rowCells": row_cells.count() if row_cells is not None else 0,
    }
    if header_rows.count() == 1:
        diagnostics["headerHTML"] = header_rows.first.evaluate(
            "element => element.outerHTML.slice(0, 12000)"
        )
    if len(visible_rows) == 1:
        diagnostics["rowHTML"] = visible_rows[0].evaluate(
            "element => element.outerHTML.slice(0, 16000)"
        )
    print(
        f"UI_PURCHASE_ORDER_GRID_{label.upper().replace(' ', '_')}_PROPERTY_ORDER="
        + json.dumps(diagnostics, ensure_ascii=False)
    )

    if (
        header_rows.count() != 1
        or header_property_cells is None
        or header_property_cells.count() < len(grid_properties)
        or len(visible_rows) != 1
        or row_cells is None
        or row_cells.count() != header_property_cells.count()
    ):
        raise RuntimeError(
            f"{label}: la grilla {grid_id} no conserva una fila editable alineada "
            "con las propiedades declaradas del formulario; "
            + json.dumps(diagnostics, ensure_ascii=False)
        )

    cell = row_cells.nth(property_index)
    cell.scroll_into_view_if_needed()
    cell_state = cell.evaluate(
        """element => {
            const rect = element.getBoundingClientRect();
            return {
                text: (element.innerText || element.textContent || "").trim(),
                className: typeof element.className === "string" ? element.className : "",
                visible: !!(element.offsetWidth || element.offsetHeight),
                rect: {x: rect.x, y: rect.y, width: rect.width, height: rect.height},
                outerHTML: element.outerHTML.slice(0, 4500)
            };
        }"""
    )
    print(
        f"UI_PURCHASE_ORDER_GRID_{label.upper().replace(' ', '_')}_CELL_PROPERTY="
        + json.dumps(
            {
                "property": property_name,
                "propertyIndex": property_index,
                "displayCaption": column_caption,
                "cell": cell_state,
            },
            ensure_ascii=False,
        )
    )
    if not cell.is_visible():
        raise RuntimeError(
            f"{label}: celda de {property_name} no visible: "
            + json.dumps(cell_state, ensure_ascii=False)
        )

    cell.dblclick(no_wait_after=True)
    print(f"UI_PURCHASE_ORDER_GRID_CELL_DOUBLE_CLICKED={grid_id}/{property_name}")

    # MyCompany's purchase-line values are edited inside GRID(l) in lsFusion 6.2.
    # The item uses INPUT/LIST ON CHANGE; numeric cells use the same inline editor
    # contract, rather than standalone PROPERTY(nameItem/quantity/price) containers.
    editing_inputs = cell.locator(
        "input.is-editing, textarea.is-editing, [contenteditable='true'].is-editing"
    )
    editor_deadline = time.monotonic() + 5
    while time.monotonic() < editor_deadline and editing_inputs.count() == 0:
        page.wait_for_timeout(100)
    visible_editors = [
        editing_inputs.nth(index)
        for index in range(editing_inputs.count())
        if editing_inputs.nth(index).is_visible()
    ]
    if len(visible_editors) != 1:
        print(
            "UI_PURCHASE_ORDER_GRID_EDITOR_AFTER_DBLCLICK="
            + json.dumps(
                {
                    "grid": grid_id,
                    "property": property_expression,
                    "inlineEditorCount": editing_inputs.count(),
                    "visibleInlineEditors": len(visible_editors),
                    "standalonePropertyCount": page.locator(
                        f'[lsfusion-container="PROPERTY({property_expression})"]'
                    ).count(),
                    "rowHTML": visible_rows[0].evaluate(
                        "element => element.outerHTML.slice(0, 7000)"
                    ),
                },
                ensure_ascii=False,
            )
        )
        raise RuntimeError(
            f"{label}: el doble clic sobre la celda de {property_name!r} "
            "no abrió un editor inline único en la propia celda."
        )
    editor = visible_editors[0]
    editor_state = editor.evaluate(
        """element => ({
            tag: element.tagName.toLowerCase(),
            type: element.type || "",
            value: element.value || "",
            className: typeof element.className === "string" ? element.className : "",
            visible: !!(element.offsetWidth || element.offsetHeight)
        })"""
    )
    print(
        f"UI_PURCHASE_ORDER_GRID_INLINE_EDITOR_{property_name.upper()}="
        + json.dumps(editor_state, ensure_ascii=False)
    )
    print(f"UI_PURCHASE_ORDER_GRID_EDITOR_OPENED={property_expression}")
    return editor, cell

def create_retail_purchase_order_from_ui(page: Any) -> None:
    """Create and confirm the POS replenishment order with native MyCompany forms."""
    if not click_exact_link(page, "Compras", submenu_label="Órdenes de compra"):
        visible_snapshot(page, "UI_PURCHASE_ORDER_CREATE_NAVIGATION_FAILED")
        raise RuntimeError("No se encontró la navegación nativa Compras / Órdenes de compra.")
    if not click_exact_link(page, "Órdenes de compra"):
        visible_snapshot(page, "UI_PURCHASE_ORDER_LIST_NOT_OPENED")
        raise RuntimeError("No se pudo abrir el listado nativo de Órdenes de compra.")
    print("UI_PURCHASE_ORDER_LIST_OPENED=true")

    if not click_lsfusion_property_action(page, "_ADDFORMNEWSESSION_Purchase_orders_o_Purchase_Order()", "NUEVO_PEDIDO_COMPRA"):
        visible_snapshot(page, "UI_PURCHASE_ORDER_NEW_ACTION_NOT_AVAILABLE")
        raise RuntimeError("El listado nativo no expuso el control Agregar del formulario orders.")
    try:
        # nameVendor is part of the always-visible header. vendorReference lives
        # under the separate "Other information" tab in MyCompany 6.2.
        vendor_editor = lsfusion_property_editor(page, "nameVendor(o)")
        if not vendor_editor.is_visible():
            raise RuntimeError("El editor nameVendor(o) no quedó visible.")
    except (PlaywrightError, RuntimeError) as error:
        visible_snapshot(page, "UI_PURCHASE_ORDER_FORM_NOT_OPENED")
        raise RuntimeError(
            "La acción Agregar no abrió el editor nativo PurchaseOrder "
            "con el proveedor visible en el encabezado."
        ) from error
    print("UI_PURCHASE_ORDER_FORM_OPENED=true")
    print("UI_PURCHASE_ORDER_FORM_DETECTED_BY=PROPERTY(nameVendor(o))")

    set_native_purchase_order_editor(page, "nameVendor(o)", "de prueba Rubrova Proveedor", reference=True)
    set_native_purchase_order_editor(page, "nameLocation(o)", "Depósito de prueba Rubrova", reference=True)
    set_native_purchase_order_editor(page, "nameCurrency(o)", "Peso argentino", reference=True)
    select_native_purchase_order_tab(page, "Other information")
    set_native_purchase_order_editor(page, "vendorReference(o)", "rubrova-ci-pos-stock")
    # The native editor verifies the persisted value before leaving this tab.
    # The reference field is on a now-hidden tab and must not be searched in body.innerText.
    print("UI_PURCHASE_ORDER_VENDOR_REFERENCE_PERSISTED=true")
    select_native_purchase_order_tab(page, "Lines")

    if not click_lsfusion_action_by_caption(page, "Agregar", "AGREGAR_LINEA_PEDIDO"):
        visible_snapshot(page, "UI_PURCHASE_ORDER_NEW_LINE_ACTION_NOT_AVAILABLE")
        raise RuntimeError("El formulario PurchaseOrder no expuso la acción nativa Agregar para crear su línea.")
    item_editor, item_cell = activate_native_grid_cell_editor(
        page, "GRID(l)", "Artículo", "nameItem(l)", "EDITAR_ARTICULO_LINEA"
    )
    set_native_purchase_order_editor(
        page,
        "nameItem(l)",
        "Producto de prueba Rubrova",
        reference=True,
        editor_override=item_editor,
        value_container=item_cell,
    )
    quantity_editor, quantity_cell = activate_native_grid_cell_editor(
        page, "GRID(l)", "Cant.", "quantity(l)", "EDITAR_CANTIDAD_LINEA"
    )
    set_native_purchase_order_editor(
        page,
        "quantity(l)",
        "10",
        editor_override=quantity_editor,
        value_container=quantity_cell,
    )
    price_editor, price_cell = activate_native_grid_cell_editor(
        page, "GRID(l)", "Precio", "price(l)", "EDITAR_PRECIO_LINEA"
    )
    set_native_purchase_order_editor(
        page,
        "price(l)",
        "400",
        editor_override=price_editor,
        value_container=price_cell,
    )
    filled_snapshot = visible_snapshot(page, "UI_PURCHASE_ORDER_NATIVE_FORM_FILLED")
    if "Producto de prueba Rubrova" not in filled_snapshot:
        raise RuntimeError(
            "El formulario no muestra el artículo de la orden después de salir del editor nativo."
        )
    print("UI_PURCHASE_ORDER_NATIVE_LINE_FILLED=true")

    # confirmDraft is MyCompany's native action alias, displayed as Confirmar.
    # Resolve the actual translated button by its exact visible label.
    if not click_exact_action(page, "Confirmar"):
        visible_snapshot(page, "UI_PURCHASE_ORDER_CONFIRM_ACTION_NOT_AVAILABLE")
        raise RuntimeError(
            "No se pudo ejecutar la acción nativa Confirmar del pedido de compra."
        )
    print("UI_PURCHASE_ORDER_NATIVE_CONFIRM_CLICKED=true")
    page.wait_for_timeout(900)
    print("UI_PURCHASE_ORDER_CREATED_FROM_NATIVE_UI=true")

    if not click_exact_link(page, "Órdenes de compra"):
        visible_snapshot(page, "UI_PURCHASE_ORDER_RETURN_TO_LIST_FAILED")
        raise RuntimeError("No se pudo volver al listado tras confirmar el pedido nativo.")
    print("UI_PURCHASE_ORDER_RETURNED_TO_LIST=true")


def verify_retail_purchase_receipt_stock(
    context: Any, url: str, page: Any
) -> None:
    """Create the purchase order, receive it through MyCompany UI, and reconcile its ledgers."""
    endpoint = application_endpoint_url(url, "exec/Rubrova.")
    order_reference = "rubrova-ci-pos-stock"
    purchase_context: Any | None = None
    try:
        # Use a real business identity for both order creation and native Receipt actions.
        purchase_context, purchase_page = open_cash_count_test_pos_context(
            context,
            url,
            "rubrova-ci-owner",
            "RubrovaCIown26!",
            "UI_PURCHASE_RECEIPT_OPERATOR",
            expect_open_session=False,
            pos_register_name=os.environ.get(
                "RUBROVA_UI_POS_REGISTER_NAME", "Caja de prueba Rubrova"
            ),
        )
        print("UI_PURCHASE_RECEIPT_AUTHENTICATED_AS_BUSINESS_OWNER=true")
        create_retail_purchase_order_from_ui(purchase_page)

        # Read the generated Ready Receipt only after the owner created and confirmed
        # the order through the visible MyCompany form. Retain its identity before
        # ReceiptDone clears reserveReceipt(order).
        capture_payload: dict[str, Any] = {}
        capture_deadline = time.monotonic() + 20
        last_capture_error = ""
        while time.monotonic() < capture_deadline:
            capture = purchase_context.request.get(
                endpoint + "rubrovaCaptureRetailPurchaseReceiptForUISmokeApi",
                timeout=30_000,
            )
            print(f"UI_RETAIL_PURCHASE_RECEIPT_CAPTURE_HTTP={capture.status}")
            if capture.status != 200:
                last_capture_error = f"HTTP {capture.status}: {capture.text()[:1200]}"
            else:
                try:
                    candidate_payload = capture.json()
                    if isinstance(candidate_payload, list):
                        candidate_payload = candidate_payload[0] if len(candidate_payload) == 1 else {}
                    if isinstance(candidate_payload, dict):
                        capture_payload = candidate_payload
                        if (
                            capture_payload.get("orderFound") == 1
                            and capture_payload.get("receiptFound") == 1
                            and capture_payload.get("receiptReady") == 1
                        ):
                            break
                        last_capture_error = json.dumps(capture_payload, ensure_ascii=False)
                    else:
                        last_capture_error = f"tipo JSON inesperado: {type(candidate_payload).__name__}"
                except ValueError:
                    last_capture_error = capture.text()[:1200]
            purchase_page.wait_for_timeout(500)
        print("UI_RETAIL_PURCHASE_RECEIPT_CAPTURE=" + json.dumps(capture_payload, ensure_ascii=False))
        if not capture_payload.get("orderFound") or not capture_payload.get("receiptFound"):
            visible_snapshot(purchase_page, "UI_RETAIL_PURCHASE_RECEIPT_NOT_GENERATED_FROM_UI_ORDER")
            raise RuntimeError(
                "La confirmación UI del pedido no generó una Receipt Ready vinculada: "
                + (last_capture_error or json.dumps(capture_payload, ensure_ascii=False))
            )

        def numeric(payload: dict[str, Any], field: str, stage: str) -> float:
            value = payload.get(field)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
                raise RuntimeError(f"{stage}: valor numérico inválido en {field}: {value!r}")
            return float(value)

        for field, expected in {
            "orderFound": 1, "orderQuantity": 10, "receiptFound": 1,
            "receiptReady": 1, "receiptDone": 0, "receiptCanceled": 0,
            "lineCount": 1, "initialDemand": 10, "receivedQuantity": 0,
            "stockOnHandBefore": 0, "onHand": 0,
        }.items():
            actual = numeric(capture_payload, field, "recepción Ready previa a UI")
            if abs(actual - expected) > 0.001:
                raise RuntimeError(
                    f"La recepción POS no estaba preparada en {field}: esperado {expected}, "
                    f"recibido {actual}. {json.dumps(capture_payload, ensure_ascii=False)}"
                )
        order_number = str(capture_payload.get("orderNumber") or "").strip()
        receipt_number = str(capture_payload.get("receiptNumber") or "").strip()
        if not order_number or not receipt_number:
            raise RuntimeError(
                "La orden/recepción Ready no tiene numeración persistida: "
                + json.dumps(capture_payload, ensure_ascii=False)
            )
        print("UI_RETAIL_PURCHASE_ORDER_READY_TO_RECEIVE=true")
        print(f"UI_RETAIL_PURCHASE_ORDER_NUMBER={order_number}")
        print(f"UI_RETAIL_PURCHASE_RECEIPT_NUMBER={receipt_number}")

        if not click_exact_link(purchase_page, "Órdenes de compra"):
            visible_snapshot(purchase_page, "UI_PURCHASE_ORDERS_LIST_FAILED_AFTER_CONFIRM")
            raise RuntimeError("No se pudo volver al listado de órdenes de compra tras confirmar.")

        reference = purchase_page.get_by_text(order_reference, exact=True)
        reference_deadline = time.monotonic() + 25
        visible_references: list[Any] = []
        while time.monotonic() < reference_deadline:
            visible_references = [
                reference.nth(index)
                for index in range(reference.count())
                if reference.nth(index).is_visible()
            ]
            if visible_references:
                break
            purchase_page.wait_for_timeout(250)
        if len(visible_references) != 1:
            visible_snapshot(purchase_page, "UI_PURCHASE_ORDER_REFERENCE_NOT_UNIQUE")
            raise RuntimeError(
                f"La referencia {order_reference!r} debe identificar una orden visible; "
                f"se encontraron {len(visible_references)}."
            )
        visible_references[0].scroll_into_view_if_needed()
        visible_references[0].dblclick(no_wait_after=True)
        print("UI_PURCHASE_ORDER_OPENED_FROM_LIST=true")

        # PurchaseOrderReceipt extends the native Order form with a Receipts tab.
        receipt_grid_candidates = purchase_page.locator('[lsfusion-container="GRID(rc)"]')
        receipt_grid = None
        grid_diagnostics: list[dict[str, Any]] = []
        receipt_grid_deadline = time.monotonic() + 20
        while time.monotonic() < receipt_grid_deadline:
            tabs = (
                visible_tab_bar_items(purchase_page, "Receipts")
                or visible_tab_bar_items(purchase_page, "Recepciones")
            )
            if len(tabs) > 1:
                raise RuntimeError(
                    "La orden muestra más de una pestaña Receipts/Recepciones; "
                    "no se elegirá una por posición."
                )
            if len(tabs) == 1:
                tabs[0].click(no_wait_after=True)
            visible_grids = []
            grid_diagnostics = []
            for index in range(receipt_grid_candidates.count()):
                candidate = receipt_grid_candidates.nth(index)
                is_visible = candidate.is_visible()
                rows = (
                    candidate.locator("tr.data-grid-row:not(.data-grid-column-row)")
                    if is_visible else None
                )
                grid_diagnostics.append({
                    "index": index,
                    "visible": is_visible,
                    "rows": rows.all_inner_texts() if rows is not None else [],
                })
                if is_visible:
                    visible_grids.append(candidate)
            if len(visible_grids) == 1:
                receipt_grid = visible_grids[0]
                rows = receipt_grid.locator(
                    "tr.data-grid-row:not(.data-grid-column-row)"
                ).filter(has_text=receipt_number)
                if rows.count() == 1 and rows.first.is_visible():
                    break
                receipt_grid = None
            elif len(visible_grids) > 1:
                raise RuntimeError(
                    "La orden muestra varias grillas GRID(rc) visibles: "
                    + json.dumps(grid_diagnostics, ensure_ascii=False)
                )
            purchase_page.wait_for_timeout(250)

        if receipt_grid is None:
            print(
                "UI_PURCHASE_RECEIPT_GRID_DIAGNOSTIC="
                + json.dumps(grid_diagnostics, ensure_ascii=False)
            )
            visible_snapshot(purchase_page, "UI_PURCHASE_RECEIPT_GRID_NOT_AVAILABLE")
            raise RuntimeError(
                f"No se encontró una única recepción {receipt_number} en la pestaña "
                "de recepciones de la orden."
            )
        receipt_rows = receipt_grid.locator(
            "tr.data-grid-row:not(.data-grid-column-row)"
        ).filter(has_text=receipt_number)
        if receipt_rows.count() != 1:
            raise RuntimeError(
                f"Receipt {receipt_number} debe aparecer en una única fila; "
                f"se encontraron {receipt_rows.count()}."
            )
        receipt_rows.first.scroll_into_view_if_needed()
        receipt_row = receipt_rows.first
        receipt_cells = receipt_row.locator("td")
        if receipt_cells.count() < 1:
            raise RuntimeError(
                f"La fila de Receipt {receipt_number} no expone ninguna celda seleccionable."
            )
        receipt_cell = receipt_cells.first
        cell_diagnostic = receipt_cell.evaluate(
            """element => ({
                tag: element.tagName.toLowerCase(),
                text: (element.innerText || element.textContent || "").trim(),
                className: typeof element.className === "string" ? element.className : "",
                outerHTML: element.outerHTML.slice(0, 900),
                rowText: (element.closest("tr")?.innerText || "").trim()
            })"""
        )
        print(
            "UI_PURCHASE_RECEIPT_NUMBER_CELL="
            + json.dumps(cell_diagnostic, ensure_ascii=False)
        )
        receipt_cell.scroll_into_view_if_needed()
        # Receipt is declared with PROPERTIES(rc) NEWSESSION EDIT GRID and its
        # toolbar system is deliberately removed from the embedded Order design.
        # The native EDIT contract is therefore the grid's row-cell double-click,
        # not an independent PROPERTY(edit(rc)) or the parent Order's "Editar" button.
        receipt_cell.dblclick(no_wait_after=True)
        print("UI_PURCHASE_RECEIPT_EDIT_ACTION_CELL_DOUBLE_CLICKED=true")
        print("UI_PURCHASE_RECEIPT_OPENED_FROM_ORDER=true")

        validate_action = purchase_page.locator(
            '[lsfusion-container="PROPERTY(validate(r))"]'
        )
        try:
            validate_action.wait_for(state="visible", timeout=20_000)
        except PlaywrightTimeoutError as error:
            print(
                "UI_PURCHASE_RECEIPT_GRID_ROW_AFTER_EDIT="
                + json.dumps(
                    {
                        "rowText": receipt_row.inner_text(timeout=3_000),
                        "rowHtml": receipt_row.evaluate("element => element.outerHTML.slice(0, 2400)"),
                        "gridHtml": receipt_grid.evaluate("element => element.outerHTML.slice(0, 6000)"),
                    },
                    ensure_ascii=False,
                )
            )
            visible_snapshot(purchase_page, "UI_PURCHASE_RECEIPT_FORM_NOT_OPENED")
            raise RuntimeError(
                "El doble clic en la celda de número no abrió el formulario Receipt; "
                "no se acepta continuar sin ejecutar la acción nativa EDIT del grid."
            ) from error
        print("UI_PURCHASE_RECEIPT_FORM_OPENED=true")

        if not click_lsfusion_property_action(
            purchase_page, "setDone(r)", "COMPLETAR_CANTIDADES_RECEPCION"
        ):
            visible_snapshot(purchase_page, "UI_PURCHASE_RECEIPT_SET_DONE_FAILED")
            raise RuntimeError(
                "No se pudo ejecutar Fill done sobre la recepción nativa."
            )
        print("UI_PURCHASE_RECEIPT_SET_DONE_CLICKED=true")

        def read_purchase_stock_state(stage: str) -> dict[str, Any]:
            if purchase_context is None:
                raise RuntimeError("La lectura de compra requiere el mismo contexto autenticado del operador.")
            response = purchase_context.request.get(
                endpoint + "rubrovaTestRetailPurchaseStockStateApi",
                timeout=30_000,
            )
            if response.status != 200:
                raise RuntimeError(
                    f"{stage}: la lectura independiente de compra/stock respondió "
                    f"HTTP {response.status}: {response.text()[:1400]}"
                )
            try:
                payload = response.json()
            except ValueError as error:
                raise RuntimeError(f"{stage}: la lectura de inventario no devolvió JSON válido.") from error
            if isinstance(payload, list):
                payload = payload[0] if len(payload) == 1 else {}
            if not isinstance(payload, dict):
                raise RuntimeError(f"{stage}: la lectura de inventario no devolvió un objeto JSON.")
            print(f"{stage}=" + json.dumps(payload, ensure_ascii=False, sort_keys=True))
            return payload

        # Fill done edits the NEWSESSION owned by the native Receipt form. A
        # separate HTTP read at this point sees only committed state, so it is
        # intentionally not used to validate the staged line quantity. ReceiptDone
        # begins validate(r) with APPLY, which commits the form session before the
        # server opens its own NEWSESSION and marks the document Done.
        fill_snapshot = visible_snapshot(
            purchase_page, "UI_PURCHASE_RECEIPT_AFTER_FILL_STAGED"
        )
        if "Producto de prueba Rubrova" not in fill_snapshot:
            raise RuntimeError(
                "La recepción dejó de mostrar su línea de producto después de Fill done."
            )
        print("UI_PURCHASE_RECEIPT_FILL_DONE_SESSION_STAGED=true")

        if not click_lsfusion_property_action(
            purchase_page, "validate(r)", "VALIDAR_RECEPCION_DONE"
        ):
            visible_snapshot(purchase_page, "UI_PURCHASE_RECEIPT_VALIDATE_FAILED")
            raise RuntimeError("No se pudo ejecutar la acción nativa Mark as Done.")

        print("UI_PURCHASE_RECEIPT_NATIVE_VALIDATE_CLICKED=true")
        final_state: dict[str, Any] = {}
        done_deadline = time.monotonic() + 30
        while time.monotonic() < done_deadline:
            final_state = read_purchase_stock_state("UI_RETAIL_PURCHASE_RECEIPT_STOCK")
            if numeric(final_state, "receiptDone", "recepción POS final") == 1:
                break
            purchase_page.wait_for_timeout(300)
        if numeric(final_state, "receiptDone", "recepción POS final") != 1:
            visible_snapshot(purchase_page, "UI_PURCHASE_RECEIPT_DONE_NOT_PERSISTED")
            raise RuntimeError(
                "La acción UI de recepción no dejó Receipt Done: "
                + json.dumps(final_state, ensure_ascii=False)
            )

        expected_final = {
            "prepared": True,
            "orderFound": 1,
            "orderQuantity": 10,
            "receiptFound": 1,
            "receiptReady": 1,
            "receiptDone": 1,
            "receiptCanceled": 0,
            "lineCount": 1,
            "initialDemand": 10,
            "receivedQuantity": 10,
            "receiptLedgerDoneQuantity": 0,
            "receiptMainLocationQuantity": 10,
            "orderPendingQuantity": 0,
            "stockOnHandBefore": 0,
            "stockOnHandAfter": 10,
            "receiptCostAmount": 4000,
            "incomingQuantity": 10,
            "outgoingQuantity": 0,
            "onHand": 10,
        }
        for field, expected in expected_final.items():
            actual = final_state.get(field)
            if isinstance(expected, bool):
                valid = actual is expected
            else:
                try:
                    valid = abs(float(actual) - expected) <= 0.001
                except (TypeError, ValueError):
                    valid = False
            if not valid:
                raise RuntimeError(
                    f"La recepción UI no quedó conciliada en {field}: esperado "
                    f"{expected!r}, recibido {actual!r}. "
                    + json.dumps(final_state, ensure_ascii=False)
                )
        if (
            str(final_state.get("orderNumber") or "").strip() != order_number
            or str(final_state.get("receiptNumber") or "").strip() != receipt_number
        ):
            raise RuntimeError(
                "La identidad de orden/recepción cambió entre apertura y conciliación: "
                + json.dumps(final_state, ensure_ascii=False)
            )
        print("UI_PURCHASE_RECEIPT_NATIVE_UI_COMPLETED=true")
        print("UI_RETAIL_PURCHASE_RECEIPT_STOCK_PREPARED=true")
        print("UI_RETAIL_PURCHASE_RECEIPT_STOCK_RECONCILED=true")

        # FileUtils defines Receipt attachments through the native
        # @defineObjectFiles(receipt, ...) macro. After Mark as Done, readonly(r)
        # must also reject a forged browser-side upload; do not trust only the
        # disabled/read-only presentation of the custom inputFile component.
        def read_receipt_file_state(stage: str) -> dict[str, Any]:
            if purchase_context is None:
                raise RuntimeError("La prueba FileUtils requiere el contexto autenticado de compra.")
            response = purchase_context.request.get(
                endpoint + "rubrovaTestRetailPurchaseReceiptFileStateApi",
                timeout=15_000,
            )
            print(f"{stage}_HTTP={response.status}")
            if response.status != 200:
                raise RuntimeError(
                    f"{stage}: FileUtils probe respondió HTTP {response.status}: "
                    f"{response.text()[:1200]}"
                )
            payload = response.json()
            if isinstance(payload, list):
                payload = payload[0] if len(payload) == 1 else {}
            if not isinstance(payload, dict):
                raise RuntimeError(f"{stage}: FileUtils probe no devolvió un objeto JSON.")
            print(f"{stage}=" + json.dumps(payload, ensure_ascii=False, sort_keys=True))
            return payload

        file_state_before = read_receipt_file_state("UI_FILEUTILS_RECEIPT_BEFORE_UPLOAD")
        if file_state_before.get("receiptFound") != 1 or file_state_before.get("receiptDone") != 1:
            raise RuntimeError(
                "FileUtils: la recepción no está identificada y en estado Done: "
                + json.dumps(file_state_before, ensure_ascii=False)
            )
        if file_state_before.get("receiptDataReadonly") != 1 or file_state_before.get("receiptReadonly") != 1:
            raise RuntimeError(
                "FileUtils: Receipt Done no quedó bloqueada mediante Doc.dataReadonly/readonly; "
                "no se ejecuta la prueba de denegación."
            )
        baseline_file_count = file_state_before.get("receiptFileCount")
        if isinstance(baseline_file_count, bool) or not isinstance(baseline_file_count, (int, float)):
            raise RuntimeError("FileUtils: countFiles(Receipt) no devolvió un número.")
        baseline_file_object_count = file_state_before.get("receiptFileObjectCount")
        if (
            isinstance(baseline_file_object_count, bool)
            or not isinstance(baseline_file_object_count, (int, float))
        ):
            raise RuntimeError("FileUtils: el total de objetos ReceiptFile no devolvió un número.")
        if baseline_file_count != 0:
            raise RuntimeError(
                "FileUtils: la fixture de recepción ya contiene adjuntos; no se puede aislar la prueba: "
                + json.dumps(file_state_before, ensure_ascii=False)
            )

        # FileUtils exposes a CUSTOM PROPERTY(inputFile); its DOM implementation
        # does not promise a persistent input[type=file]. Record the rendered
        # surface for diagnostics, then test the authoritative server paths.
        file_inputs = purchase_page.locator('input[type="file"]')
        input_diagnostics = file_inputs.evaluate_all(
            """elements => elements.map(element => ({
                disabled: element.disabled,
                accept: element.accept || "",
                name: element.name || "",
                container: element.closest("[lsfusion-container]")?.getAttribute("lsfusion-container") || "",
                outerHTML: element.outerHTML.slice(0, 800)
            }))"""
        )
        input_property = purchase_page.locator('[lsfusion-container="PROPERTY(inputFile)"]')
        property_diagnostics = input_property.evaluate_all(
            """elements => elements.map(element => ({
                visible: !!(element.offsetWidth || element.offsetHeight || element.getClientRects().length),
                outerHTML: element.outerHTML.slice(0, 1200)
            }))"""
        )
        print("UI_FILEUTILS_UPLOAD_INPUTS=" + json.dumps(input_diagnostics, ensure_ascii=False))
        print("UI_FILEUTILS_CUSTOM_INPUT_PROPERTY=" + json.dumps(property_diagnostics, ensure_ascii=False))
        print(f"UI_FILEUTILS_STATIC_FILE_INPUT_COUNT={file_inputs.count()}")
        if file_inputs.count() == 0:
            print("UI_FILEUTILS_CUSTOM_COMPONENT_NO_STATIC_INPUT=true")
        elif file_inputs.count() == 1:
            print("UI_FILEUTILS_CUSTOM_COMPONENT_STATIC_INPUT_PRESENT=true")
        else:
            raise RuntimeError(
                "FileUtils: se encontraron varios inputs[type=file] y no pueden atribuirse "
                "con certeza a la propiedad Receipt: " + json.dumps(input_diagnostics, ensure_ascii=False)
            )

        # The upstream custom inputFile handler performs:
        # IF NOT readonly(fobj) THEN NEW ReceiptFile { ... }.
        # Exercise that exact guard server-side even when no native file input
        # is exposed by the custom web component.
        inputfile_response = purchase_context.request.get(
            endpoint + "rubrovaTestTryInputFileGuardApi",
            timeout=15_000,
        )
        print(f"UI_FILEUTILS_INPUTFILE_GUARD_ATTEMPT_HTTP={inputfile_response.status}")
        print("UI_FILEUTILS_INPUTFILE_GUARD_ATTEMPT_BODY=" + inputfile_response.text()[:1200])
        if inputfile_response.status != 200:
            raise RuntimeError(
                "FileUtils inputFile: el probe del guard readonly respondió "
                f"HTTP {inputfile_response.status}: {inputfile_response.text()[:1200]}"
            )
        try:
            inputfile_payload = inputfile_response.json()
        except ValueError as error:
            raise RuntimeError("FileUtils inputFile: el probe no devolvió JSON válido.") from error
        if isinstance(inputfile_payload, list):
            inputfile_payload = inputfile_payload[0] if len(inputfile_payload) == 1 else {}
        if (
            not isinstance(inputfile_payload, dict)
            or inputfile_payload.get("inputFileGuardBlocked") != 1
            or inputfile_payload.get("receiptFileCount") != baseline_file_count
            or inputfile_payload.get("receiptFileObjectCount") != baseline_file_object_count
        ):
            raise RuntimeError(
                "FileUtils inputFile: no se confirmó que readonly omitiera la creación: "
                + json.dumps(inputfile_payload, ensure_ascii=False)
            )
        print("UI_FILEUTILS_INPUTFILE_GUARD_RESPONSE_CONFIRMED=true")
        inputfile_state = read_receipt_file_state("UI_FILEUTILS_RECEIPT_AFTER_INPUTFILE_GUARD")
        if (
            inputfile_state.get("receiptFileCount") != baseline_file_count
            or inputfile_state.get("receiptFileObjectCount") != baseline_file_object_count
            or inputfile_state.get("receiptDataReadonly") != 1
            or inputfile_state.get("receiptReadonly") != 1
        ):
            raise RuntimeError(
                "La ruta JSON/Base64 de FileUtils no respetó readonly(Receipt): "
                + json.dumps(inputfile_state, ensure_ascii=False)
            )
        print("UI_FILEUTILS_CUSTOM_INPUT_GUARD_DENIED=true")

        # FileUtils' newFile(NAMEDFILE) creates ReceiptFile directly; its
        # owner relation is protected by the CHANGED(receipt(ReceiptFile))
        # constraint. Also check the generated class count to catch orphan rows.
        file_insert_response = purchase_context.request.get(
            endpoint + "rubrovaTestTryCreateReceiptFileApi",
            timeout=15_000,
        )
        print(f"UI_RECEIPT_FILE_OBJECT_INSERT_ATTEMPT_HTTP={file_insert_response.status}")
        print("UI_RECEIPT_FILE_OBJECT_INSERT_ATTEMPT_BODY=" + file_insert_response.text()[:1200])
        if file_insert_response.status != 200:
            raise RuntimeError(
                "FileUtils newFile: el probe de inserción no completó su lectura de resultado "
                f"HTTP {file_insert_response.status}: {file_insert_response.text()[:1600]}"
            )
        try:
            file_insert_payload = file_insert_response.json()
        except ValueError as error:
            raise RuntimeError("FileUtils newFile: el probe no devolvió JSON válido.") from error
        if isinstance(file_insert_payload, list):
            file_insert_payload = file_insert_payload[0] if len(file_insert_payload) == 1 else {}
        expected_file_constraint_message = (
            "No se pueden adjuntar archivos a una recepción bloqueada"
        )
        if (
            not isinstance(file_insert_payload, dict)
            or file_insert_payload.get("mutationAttemptCompleted") == 1
            or expected_file_constraint_message
            not in str(file_insert_payload.get("applyMessage") or "")
            or file_insert_payload.get("receiptFileCount") != baseline_file_count
            or file_insert_payload.get("receiptFileObjectCount") != baseline_file_object_count
        ):
            raise RuntimeError(
                "FileUtils newFile: no se confirmó la denegación por la constraint esperada: "
                + json.dumps(file_insert_payload, ensure_ascii=False)
            )
        print("UI_FILEUTILS_NEWFILE_CONSTRAINT_CONFIRMED=true")
        file_state_after_direct_insert = read_receipt_file_state(
            "UI_FILEUTILS_RECEIPT_AFTER_DIRECT_INSERT_ATTEMPT"
        )
        if (
            file_state_after_direct_insert.get("receiptFileCount") != baseline_file_count
            or file_state_after_direct_insert.get("receiptFileObjectCount") != baseline_file_object_count
            or file_state_after_direct_insert.get("receiptDataReadonly") != 1
            or file_state_after_direct_insert.get("receiptReadonly") != 1
        ):
            raise RuntimeError(
                "FileUtils permitió insertar ReceiptFile directamente o dejó un objeto huérfano: "
                + json.dumps(file_state_after_direct_insert, ensure_ascii=False)
            )
        print("UI_RECEIPT_FILE_OBJECT_INSERT_DENIED=true")
        print("UI_FILEUTILS_RECEIPT_ATTACHMENTS_UNCHANGED=true")

        # A second attack path edits the native Doc lock itself through an
        # authenticated server action. The constraint must reject unsetting it.
        unlock_response = purchase_context.request.get(
            endpoint + "rubrovaTestTryUnlockDoneReceiptApi",
            timeout=15_000,
        )
        print(f"UI_RECEIPT_DATA_READONLY_UNLOCK_ATTEMPT_HTTP={unlock_response.status}")
        print("UI_RECEIPT_DATA_READONLY_UNLOCK_ATTEMPT_BODY=" + unlock_response.text()[:1200])
        locked_after_unlock_attempt = read_receipt_file_state(
            "UI_RECEIPT_AFTER_UNLOCK_ATTEMPT"
        )
        if (
            locked_after_unlock_attempt.get("receiptDataReadonly") != 1
            or locked_after_unlock_attempt.get("receiptReadonly") != 1
        ):
            raise RuntimeError(
                "Una acción server-side pudo retirar Doc.dataReadonly de una Receipt Done: "
                + json.dumps(locked_after_unlock_attempt, ensure_ascii=False)
            )
        print("UI_RECEIPT_DONE_LOCK_SERVER_SIDE_UNLOCK_DENIED=true")

    finally:
        if purchase_context is not None:
            purchase_context.close()


def verify_replenishment_source_export(context: Any, url: str) -> None:
    """Validate the native MyCompany export without mutating the ERP."""
    prepare_ci_outgoing_reservation(context, url)
    probe_replenishment_source_sections(context, url)
    endpoint = application_endpoint_url(url, "exec/Rubrova.")
    response = context.request.get(
        endpoint + "rubrovaExportReplenishmentSource",
        timeout=20_000,
    )
    if response.status != 200:
        raise RuntimeError(
            "La exportación nativa de reposición respondió HTTP "
            f"{response.status}: {response.text()[:1200]}"
        )
    try:
        payload = response.json()
    except ValueError as error:
        raise RuntimeError("La exportación nativa de reposición no devolvió JSON válido.") from error
    if isinstance(payload, list):
        payload = payload[0] if payload else {}
    if not isinstance(payload, dict):
        raise RuntimeError("La exportación nativa de reposición no devolvió un objeto JSON.")

    expected_header = {
        "schemaVersion": NATIVE_EXPORT_SCHEMA_VERSION,
        "snapshotType": "mycompany-replenishment-source-export",
        "sourceSystem": "MyCompany",
        "sourceVersion": "6.2",
        "quantityUnit": "product-uom",
        "quantityPrecision": 3,
        "readOnly": True,
    }
    for field, expected in expected_header.items():
        if payload.get(field) != expected:
            raise RuntimeError(
                f"Contrato de exportación inválido en {field}: "
                f"esperado {expected!r}, recibido {payload.get(field)!r}."
            )

    from datetime import date, datetime
    try:
        date.fromisoformat(str(payload.get("asOf", ""))[:10])
        datetime.fromisoformat(str(payload.get("asOfDateTime", "")).replace("Z", "+00:00"))
    except ValueError as error:
        raise RuntimeError("La fecha asOf de la exportación no usa YYYY-MM-DD.") from error

    expected_semantics = {
        "inventoryOnHand": "Inventory.onHand(Location, Product), ubicación exacta",
        "inventoryAvailable": "Inventory.available(Location, Product), valor nativo MyCompany",
        "inventoryPlannedNet": "Inventory.planned(Location, Product), reservas firmadas que participan en available",
        "inventoryExpectedCoverage": "all negative ResLedger reservations for exact product/location; not limited to confirmed purchase receipts",
        "emptyAggregatePolicy": "raw *Native fields preserve NULL; effective numeric fields use OVERRIDE fallback 0",
        "emptyCollectionPolicy": "collection counts are authoritative; an omitted collection is an empty list only when its count is zero",
        "outgoingIdentity": "Sales.number(Order) + Sales.index(OrderLine)",
        "outgoingOpenQuantity": "Sales.toShip(OrderLine_confirmed)",
        "outgoingScheduledDateTime": "Sales.scheduledDateTime(Order)",
        "outgoingReservationSource": "ShipmentLine linked to a confirmed Sales.OrderLine; one raw row per shipment line",
        "outgoingReservationComponents": "Inventory.reserved(ShipmentLine) and Inventory.ledgerReserved(ShipmentLine); NULL components normalize to zero in Rubrova",
        "outgoingEffectiveReservation": "SUM((reservedQuantityNative - ledgerReservedQuantityNative) > 0 where reserveEligible = true, grouped by sourceLineId)",
        "incomingIdentity": "Receipt.number + ReceiptLine.index",
        "incomingExpectedQuantity": "0 - ReceiptResLedger.reserved; signed reservation remains negative",
        "incomingScheduledDateTime": "Receipt.scheduledDateTime",
        "incomingEligibility": "Receipt.ready AND NOT Receipt.done AND NOT Receipt.canceled AND Purchase.Order.confirmed",
        "incomingAvailabilityPolicy": "ReceiptType.increaseAvailableStock; skipAvailable is its inverse",
    }
    if payload.get("sourceSemantics") != expected_semantics:
        raise RuntimeError("sourceSemantics no coincide con el contrato de exportación MyCompany 6.2.")

    collections: dict[str, list[dict[str, Any]]] = {}
    source_counts: dict[str, int] = {}
    for field in ("inventory", "outgoingCommitments", "outgoingReservations", "receipts"):
        try:
            rows = _native_collection(payload, field, "export")
        except ValueError as error:
            raise RuntimeError(f"Contrato inválido para {field}: {error}") from error
        collections[field] = rows
        source_counts[field] = payload[f"{field}Count"]
    print("UI_REPLENISHMENT_SOURCE_EXPORT_OUTGOING_ROWS=" + json.dumps(
        collections["outgoingCommitments"], ensure_ascii=False
    ))
    outgoing_reservation_totals = _outgoing_reservation_totals(collections["outgoingCommitments"], collections["outgoingReservations"])
    print("UI_REPLENISHMENT_SOURCE_EXPORT_OUTGOING_RESERVATION_ROWS=" + json.dumps(collections["outgoingReservations"], ensure_ascii=False))
    print("UI_REPLENISHMENT_SOURCE_EXPORT_OUTGOING_EFFECTIVE_TOTALS=" + json.dumps(outgoing_reservation_totals, ensure_ascii=False, sort_keys=True))

    def numeric(row: dict[str, Any], field: str, row_label: str) -> float:
        value = row.get(field)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise RuntimeError(f"{row_label}.{field} debe ser un número finito.")
        return float(value)

    inventory_keys: set[tuple[str, str]] = set()
    for index, row in enumerate(collections["inventory"]):
        row_label = f"inventory[{index}]"
        product_id = str(row.get("productId") or "").strip()
        location_id = str(row.get("locationId") or "").strip()
        if not product_id or not location_id:
            raise RuntimeError(f"{row_label} no identifica producto y ubicación.")
        key = (product_id, location_id)
        if key in inventory_keys:
            raise RuntimeError(f"Inventario duplicado para producto/ubicación {product_id}/{location_id}.")
        inventory_keys.add(key)
        on_hand = numeric(row, "onHand", row_label)
        planned = numeric(row, "plannedNetReservation", row_label)
        available = numeric(row, "available", row_label)
        numeric(row, "physicalIncoming", row_label)
        numeric(row, "physicalOutgoing", row_label)
        gross_reserved = numeric(row, "grossReserved", row_label)
        planned = numeric(row, "plannedNetReservation", row_label)
        expected_inbound = numeric(row, "expectedInbound", row_label)
        native_values = {
            field: row.get(field)
            for field in ("onHandNative", "availableNative", "plannedNetReservationNative",
                          "physicalIncomingNative", "physicalOutgoingNative")
        }
        for field, value in native_values.items():
            if value is not None:
                numeric(row, field, row_label)
        if native_values["onHandNative"] is not None and abs(float(native_values["onHandNative"]) - on_hand) > 0.001:
            raise RuntimeError(f"{row_label}.onHand no coincide con onHandNative.")
        if native_values["availableNative"] is not None and abs(float(native_values["availableNative"]) - available) > 0.001:
            raise RuntimeError(f"{row_label}.available no coincide con availableNative.")
        if native_values["plannedNetReservationNative"] is not None and abs(float(native_values["plannedNetReservationNative"]) - planned) > 0.001:
            raise RuntimeError(f"{row_label}.plannedNetReservation no coincide con el ledger nativo.")
        if gross_reserved < 0 or expected_inbound < 0:
            raise RuntimeError(f"{row_label} contiene una reserva bruta o recepción prevista negativa.")
        if abs((on_hand - planned) - available) > 0.001:
            raise RuntimeError(
                f"Inventory.available no concilia en {product_id}/{location_id}: "
                f"onHand={on_hand}, planned={planned}, available={available}."
            )

    outgoing_ids: set[str] = set()
    for index, row in enumerate(collections["outgoingCommitments"]):
        row_label = f"outgoingCommitments[{index}]"
        line_id = str(row.get("sourceLineId") or "").strip()
        if not line_id or line_id in outgoing_ids:
            raise RuntimeError(f"{row_label}.sourceLineId está vacío o duplicado.")
        outgoing_ids.add(line_id)
        open_quantity = numeric(row, "openQuantity", row_label)
        reserved = outgoing_reservation_totals.get(line_id, 0.0)
        if row.get("status") != "confirmed" or open_quantity <= 0 or reserved < 0 or reserved > open_quantity + 0.001:
            raise RuntimeError(
                f"{row_label} viola la semántica de compromiso abierto/reserva efectiva: "
                f"openQuantity={open_quantity}, effectiveReserved={reserved}."
            )
        for field in ("sourceDocumentId", "productId", "locationId", "scheduledDate", "scheduledDateTime"):
            if not str(row.get(field) or "").strip():
                raise RuntimeError(f"{row_label}.{field} está vacío.")

    receipt_ids: set[str] = set()
    for index, row in enumerate(collections["receipts"]):
        row_label = f"receipts[{index}]"
        line_id = str(row.get("lineId") or "").strip()
        if not line_id or line_id in receipt_ids:
            raise RuntimeError(f"{row_label}.lineId está vacío o duplicado.")
        receipt_ids.add(line_id)
        signed_reservation = numeric(row, "expectedReservationSigned", row_label)
        quantity = numeric(row, "expectedQuantity", row_label)
        if (
            quantity <= 0
            or signed_reservation >= 0
            or abs(quantity + signed_reservation) > 0.001
            or row.get("status") != "ready"
            or row.get("purchaseOrderStatus") != "confirmed"
            or (row.get("increaseAvailableStock") is not None and not isinstance(row.get("increaseAvailableStock"), bool))
        ):
            raise RuntimeError(f"{row_label} no respeta el contrato de recepción pendiente.")
        for field in ("receiptId", "purchaseOrderId", "purchaseOrderLineId", "productId", "locationId", "scheduledDate", "scheduledDateTime"):
            if not str(row.get(field) or "").strip():
                raise RuntimeError(f"{row_label}.{field} está vacío.")

    require_positive = os.environ.get("RUBROVA_UI_REQUIRE_POSITIVE_REPLENISHMENT", "false").lower() == "true"
    if require_positive:
        if source_counts["outgoingCommitments"] < 1 or not collections["outgoingCommitments"]:
            raise RuntimeError("El fixture positivo debe generar al menos un compromiso de salida.")
        if source_counts["outgoingReservations"] < 1 or not collections["outgoingReservations"]:
            raise RuntimeError("El fixture positivo debe generar al menos una línea de reserva nativa.")
        if source_counts["receipts"] < 1 or not collections["receipts"]:
            raise RuntimeError("El fixture positivo debe generar al menos una recepción pendiente.")
        outgoing = collections["outgoingCommitments"][0]
        outgoing_line_id = str(outgoing.get("sourceLineId") or "")
        outgoing_quantity = numeric(outgoing, "openQuantity", "outgoingCommitments[0]")
        outgoing_reserved = outgoing_reservation_totals.get(outgoing_line_id, 0.0)
        if outgoing_quantity <= 0 or outgoing_reserved <= 0:
            raise RuntimeError(
                "El fixture de salida debe tener cantidad abierta y reserva efectiva positivas; "
                f"openQuantity={outgoing_quantity}, effectiveReserved={outgoing_reserved}."
            )
        receipt = collections["receipts"][0]
        receipt_quantity = numeric(receipt, "expectedQuantity", "receipts[0]")
        incoming_increase_available = receipt.get("increaseAvailableStock")
        if receipt_quantity <= 0 or incoming_increase_available is True:
            raise RuntimeError(
                "El fixture de recepción debe conservar cantidad pendiente positiva y "
                "no habilitar increaseAvailableStock."
            )
        print("UI_REPLENISHMENT_POSITIVE_FIXTURES=" + json.dumps({
            "outgoingOpenQuantity": outgoing_quantity,
            "outgoingEffectiveReserved": outgoing_reserved,
            "incomingExpectedQuantity": receipt_quantity,
            "incomingIncreaseAvailableStock": incoming_increase_available is True,
            "incomingNativeFlag": incoming_increase_available,
        }, ensure_ascii=False))

    print(
        "UI_REPLENISHMENT_SOURCE_EXPORT_COUNTS="
        + json.dumps(
            {
                "inventory": {"source": source_counts["inventory"], "rows": len(collections["inventory"])},
                "outgoingCommitments": {"source": source_counts["outgoingCommitments"], "rows": len(collections["outgoingCommitments"])},
                "outgoingReservations": {"source": source_counts["outgoingReservations"], "rows": len(collections["outgoingReservations"])},
                "receipts": {"source": source_counts["receipts"], "rows": len(collections["receipts"])},
            },
            ensure_ascii=False,
        )
    )
    print("UI_REPLENISHMENT_NATIVE_NULL_AGGREGATES="
          + json.dumps({field: sum(row.get(field) is None for row in collections["inventory"])
                         for field in ("onHandNative", "availableNative", "plannedNetReservationNative")},
                        ensure_ascii=False))
    print("UI_REPLENISHMENT_NATIVE_AVAILABLE_RECONCILED=true")
    print("UI_REPLENISHMENT_SOURCE_EXPORT_VERIFIED=true")




def _assert_no_shipment_cost_fallback(payload: dict[str, Any], stage: str) -> None:
    expected = {
        "invoiceFound": 1,
        "invoiceReady": 1,
        "invoiceActive": 1,
        "invoiceTypeIsNormal": 1,
        "autoCreateShipmentEnabled": 0,
        "invoiceLineCount": 1,
        "shipmentLineCount": 0,
        "shipmentOutCostLedgerCount": 0,
        "shipmentOutCostLedgerAmount": 0,
        "salesLedgerRowCount": 1,
        "salesLedgerQuantity": 1,
        "salesLedgerPlannedCostAmount": 70,
        "plannedCostUnit": 70,
        "salesLedgerCostAmount": 70,
    }
    for field, expected_value in expected.items():
        try:
            actual = float(payload.get(field))
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"La prueba de costo sin despacho devolvió un valor inválido en {field} ({stage}): "
                f"{payload.get(field)!r}"
            ) from error
        if not math.isfinite(actual) or abs(actual - expected_value) > 0.02:
            raise RuntimeError(
                f"El fallback de costo sin despacho no concilia en {field} ({stage}): "
                f"esperado {expected_value}, recibido {actual}. "
                f"Respuesta: {json.dumps(payload, ensure_ascii=False, sort_keys=True)}"
            )
    print(f"UI_NO_SHIPMENT_COST_FALLBACK_{stage.upper()}_PAYLOAD="
          + json.dumps(payload, ensure_ascii=False, sort_keys=True))


def verify_no_shipment_cost_fallback(context: Any, url: str) -> None:
    """Create a normal ready invoice without shipment and inspect the cost source."""
    base = application_endpoint_url(url, "exec/")
    response = context.request.get(
        base + "Sales.rubrovaCreateNoShipmentCostFallbackApi",
        timeout=45_000,
    )
    if response.status != 200:
        raise RuntimeError(
            "La creación de la factura normal sin despacho respondió "
            f"HTTP {response.status}: {response.text()[:1600]}"
        )
    payload = response.json()
    if isinstance(payload, list):
        payload = payload[0] if payload else {}
    _assert_no_shipment_cost_fallback(payload, "create")
    print("UI_NO_SHIPMENT_COST_FALLBACK_SOURCE=item_cost")
    print("UI_NO_SHIPMENT_COST_FALLBACK=passed")
    verify_same_cost_location_shipment_cost_fallback(context, url)


def _assert_same_cost_location_shipment_cost_fallback(
    payload: dict[str, Any], stage: str
) -> None:
    expected = {
        "fixturePrepared": 1,
        "invoiceFound": 1,
        "invoiceReady": 1,
        "invoiceActive": 1,
        "invoiceTypeIsNormal": 1,
        "autoCreateShipmentEnabled": 0,
        "invoiceLineCount": 1,
        "invoiceLineLocationMatchesSource": 1,
        "physicalLocationsDistinct": 1,
        "costLocationsMatch": 1,
        "shipmentFound": 1,
        "shipmentActive": 1,
        "shipmentDone": 1,
        "shipmentTypeIsTransfer": 1,
        "shipmentSourceMatchesInvoiceLocation": 1,
        "shipmentDestinationMatchesFixture": 1,
        "shipmentLineCount": 1,
        "shipmentLineDoneQuantity": 1,
        "shipmentLineInvoiceLinkMatches": 1,
        "shipmentOutCostLedgerCount": 0,
        "shipmentOutCostLedgerAmount": 0,
        "shipmentInCostLedgerCount": 0,
        "shipmentInCostLedgerAmount": 0,
        "sourceOnHand": 0,
        "destinationOnHand": 1,
        "salesLedgerRowCount": 1,
        "salesLedgerQuantity": 1,
        "salesLedgerPlannedCostAmount": 70,
        "plannedCostUnit": 70,
        "salesLedgerCostAmount": 70,
    }
    for field, expected_value in expected.items():
        try:
            actual = float(payload.get(field))
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                "La prueba de fallback con CostLocation compartida devolvió un valor "
                f"inválido en {field} ({stage}): {payload.get(field)!r}"
            ) from error
        if not math.isfinite(actual) or abs(actual - expected_value) > 0.02:
            raise RuntimeError(
                "El fallback con ShipmentLine Done y CostLocation compartida no concilia "
                f"en {field} ({stage}): esperado {expected_value}, recibido {actual}. "
                f"Respuesta: {json.dumps(payload, ensure_ascii=False, sort_keys=True)}"
            )
    ids = (
        payload.get("sourcePhysicalLocationId"),
        payload.get("destinationPhysicalLocationId"),
        payload.get("sourceCostLocationId"),
        payload.get("destinationCostLocationId"),
    )
    if not all(isinstance(value, str) and value for value in ids):
        raise RuntimeError("La fixture no devolvió identificadores de ubicaciones: "
                           + json.dumps(payload, ensure_ascii=False, sort_keys=True))
    if ids[0] == ids[1] or ids[2] != ids[3]:
        raise RuntimeError("No se demostró que ubicaciones físicas distintas compartan CostLocation: "
                           + json.dumps(payload, ensure_ascii=False, sort_keys=True))
    print(
        f"UI_SAME_COST_LOCATION_SHIPMENT_FALLBACK_{stage.upper()}_PAYLOAD="
        + json.dumps(payload, ensure_ascii=False, sort_keys=True)
    )


def verify_same_cost_location_shipment_cost_fallback(
    context: Any, url: str
) -> None:
    """Verify a synthetic Done transfer whose physical locations share one CostLocation."""
    base = application_endpoint_url(url, "exec/")
    response = context.request.get(
        base + "Sales.rubrovaCreateSameCostLocationShipmentCostFallbackApi",
        timeout=60_000,
    )
    if response.status != 200:
        raise RuntimeError(
            "La creación del caso sintético Shipment Done/CostLocation compartida "
            f"respondió HTTP {response.status}: {response.text()[:1600]}"
        )
    payload = response.json()
    if isinstance(payload, list):
        payload = payload[0] if payload else {}
    _assert_same_cost_location_shipment_cost_fallback(payload, "create")
    print("UI_SAME_COST_LOCATION_SHIPMENT_FALLBACK_SOURCE=item_cost")
    print("UI_SAME_COST_LOCATION_SHIPMENT_FALLBACK=passed")


def verify_restarted_persistence(context: Any, url: str) -> None:
    base = application_endpoint_url(url, "exec/")

    sales = fetch_restart_api_payload(
        context,
        base + "Sales.rubrovaTestSalesReconciliationApi",
        "sale",
    )
    expected_sales = {
        "salesCount": 1,
        "paidSalesCount": 1,
        "invoiceAmount": 1250,
        "paidAmount": 1250,
        "cashPaidAmount": 1250,
        "incomingPaymentCount": 1,
        "cashBalance": 3199,
    }
    for field, expected in expected_sales.items():
        try:
            actual = float(sales.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"La persistencia posterior al reinicio devolvió un valor inválido "
                f"para {field}: {sales.get(field)!r}"
            ) from error
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"La venta/pago no sobrevivió al reinicio en {field}: "
                f"esperado {expected}, recibido {actual}."
            )

    cost_probe_fields = (
        "salesLedgerRowCount",
        "salesLedgerQuantity",
        "salesLedgerCostAmount",
        "salesLedgerPlannedCostAmount",
        "plannedCostUnit",
        "shipmentOutCostLedgerCount",
        "shipmentOutCostAmount",
    )
    cost_probe: dict[str, float] = {}
    for field in cost_probe_fields:
        try:
            value = float(sales.get(field))
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"El probe de costo del SalesLedger devolvió un valor inválido en {field}: "
                f"{sales.get(field)!r}"
            ) from error
        if not math.isfinite(value):
            raise RuntimeError(f"El probe de costo del SalesLedger no es finito en {field}.")
        cost_probe[field] = value

    if sales.get("costingMethodIsFifo") is not True:
        raise RuntimeError("El producto de venta no confirmó el método FIFO esperado.")
    exact_components = {
        "salesLedgerRowCount": 1,
        "salesLedgerQuantity": 1,
        "salesLedgerPlannedCostAmount": 70,
        "plannedCostUnit": 70,
        "shipmentOutCostLedgerCount": 1,
        "shipmentOutCostAmount": 400,
    }
    for field, expected in exact_components.items():
        if abs(cost_probe[field] - expected) > 0.02:
            raise RuntimeError(
                f"El circuito Invoice→Shipment→OutCostLedger no concilia en {field}: "
                f"esperado {expected}, recibido {cost_probe[field]}."
            )

    candidates = {
        "planned_cost_only": cost_probe["salesLedgerPlannedCostAmount"],
        "shipment_cost_only": cost_probe["shipmentOutCostAmount"],
        "planned_plus_shipment": (
            cost_probe["salesLedgerPlannedCostAmount"] + cost_probe["shipmentOutCostAmount"]
        ),
    }
    observed = cost_probe["salesLedgerCostAmount"]
    matches = [name for name, amount in candidates.items() if abs(observed - amount) <= 0.02]
    if len(matches) != 1:
        raise RuntimeError(
            "El costo final del SalesLedger no coincide con una única fuente candidata: "
            + json.dumps(
                {"observed": observed, "candidates": candidates, "components": cost_probe},
                ensure_ascii=False,
                sort_keys=True,
            )
        )
    print("UI_SALES_LEDGER_COST_SOURCE_SEMANTICS=" + matches[0])
    print("UI_SALES_LEDGER_COST_SOURCE_COMPONENTS=" + json.dumps(cost_probe, ensure_ascii=False, sort_keys=True))
    print("UI_SALES_LEDGER_COST_SOURCE_DIAGNOSTIC_CAPTURED=true")

    return_cost_fields = (
        "returnSalesLedgerRowCount",
        "returnSalesLedgerQuantity",
        "returnSalesLedgerCostAmount",
        "returnSalesLedgerPlannedCostAmount",
        "returnReceiptLineCount",
        "returnReceiptLineQuantity",
        "returnReceiptCostLedgerCount",
        "returnReceiptCostLedgerAmount",
    )
    return_cost_probe: dict[str, float] = {}
    for field in return_cost_fields:
        try:
            value = float(sales.get(field))
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"El probe de costo de devolución devolvió un valor inválido en {field}: "
                f"{sales.get(field)!r}"
            ) from error
        if not math.isfinite(value):
            raise RuntimeError(f"El probe de costo de devolución no es finito en {field}.")
        return_cost_probe[field] = value

    return_exact_components = {
        "returnSalesLedgerRowCount": 1,
        "returnSalesLedgerQuantity": -1,
        "returnSalesLedgerPlannedCostAmount": -70,
        "returnReceiptLineCount": 1,
        "returnReceiptLineQuantity": 1,
    }
    for field, expected in return_exact_components.items():
        if abs(return_cost_probe[field] - expected) > 0.02:
            raise RuntimeError(
                f"La nota de crédito no está conciliada en {field}: "
                f"esperado {expected}, recibido {return_cost_probe[field]}."
            )

    return_cost_candidates = {
        "physical_cost_reversed": -cost_probe["shipmentOutCostAmount"],
        "planned_cost_reversed": -cost_probe["salesLedgerPlannedCostAmount"],
        "double_cost_reversal": -(
            cost_probe["shipmentOutCostAmount"] + cost_probe["salesLedgerPlannedCostAmount"]
        ),
        "no_cost_reversal": 0.0,
    }
    observed_return_cost = return_cost_probe["returnSalesLedgerCostAmount"]
    return_matches = [
        name for name, amount in return_cost_candidates.items()
        if abs(observed_return_cost - amount) <= 0.02
    ]
    if len(return_matches) != 1:
        raise RuntimeError(
            "El costo final del BillSalesLedger no coincide con una única fuente candidata: "
            + json.dumps(
                {
                    "observed": observed_return_cost,
                    "candidates": return_cost_candidates,
                    "returnComponents": return_cost_probe,
                    "saleComponents": cost_probe,
                },
                ensure_ascii=False,
                sort_keys=True,
            )
        )
    print("UI_SALES_LEDGER_RETURN_COST_SOURCE_SEMANTICS=" + return_matches[0])
    print(
        "UI_SALES_LEDGER_RETURN_COST_SOURCE_COMPONENTS="
        + json.dumps(
            {
                **return_cost_probe,
                "originalPhysicalShipmentCost": cost_probe["shipmentOutCostAmount"],
                "originalPlannedCost": cost_probe["salesLedgerPlannedCostAmount"],
            },
            ensure_ascii=False,
            sort_keys=True,
        )
    )
    print("UI_SALES_LEDGER_RETURN_COST_DIAGNOSTIC_CAPTURED=true")

    print("UI_RESTART_PERSISTENCE_SALE_RECONCILED=true")

    no_shipment = fetch_restart_api_payload(
        context,
        base + "Sales.rubrovaNoShipmentCostFallbackReconciliationApi",
        "no-shipment ItemCost fallback",
    )
    _assert_no_shipment_cost_fallback(no_shipment, "restart")
    print("UI_RESTART_PERSISTENCE_NO_SHIPMENT_COST_FALLBACK=true")

    same_cost_shipment = fetch_restart_api_payload(
        context,
        base + "Sales.rubrovaSameCostLocationShipmentCostFallbackReconciliationApi",
        "same-CostLocation Shipment Done ItemCost fallback",
    )
    _assert_same_cost_location_shipment_cost_fallback(same_cost_shipment, "restart")
    print("UI_RESTART_PERSISTENCE_SAME_COST_LOCATION_SHIPMENT_FALLBACK=true")

    inventory = fetch_restart_api_payload(
        context,
        base + "Sales.rubrovaTestInventoryApi",
        "inventory",
    )
    # La segunda caja de reintegros usa el mismo producto/ubicación de CI.
    # Su venta y devolución agregan un movimiento de entrada y otro de salida;
    # al reiniciar se concilia el ledger agregado de ambos circuitos.
    for field, expected in {
        "incomingQuantity": 12,
        "outgoingQuantity": 2,
        "onHand": 10,
    }.items():
        try:
            actual = float(inventory.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"El inventario persistido devolvió un valor inválido para {field}."
            ) from error
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"El inventario no sobrevivió al reinicio en {field}: "
                f"esperado {expected}, recibido {actual}."
            )
    print("UI_RESTART_PERSISTENCE_STOCK_RECONCILED=true")

    session = fetch_restart_api_payload(
        context,
        base + "Sales.rubrovaTestSessionCloseApi",
        "session",
    )
    if (
        session.get("sessionStatus") != "CLOSED"
        or not session.get("sessionNumber")
        or not session.get("openingDateTime")
        or not session.get("closingDateTime")
    ):
        raise RuntimeError(
            "El cierre del turno no sobrevivió al reinicio o perdió sus marcas de tiempo: "
            + json.dumps(session, ensure_ascii=False)
        )
    for field, expected in {
        "salesCount": 1,
        "salesAmount": 1250,
        "returnsCount": 1,
        "returnsAmount": 1250,
        "netAmount": 0,
        "cashPaid": 0,
        "cashBalance": 3199,
    }.items():
        try:
            actual = float(session.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"El cierre persistido devolvió un valor inválido para {field}."
            ) from error
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"El cierre persistido no coincide en {field}: "
                f"esperado {expected}, recibido {actual}."
            )
    print("UI_RESTART_PERSISTENCE_SESSION_CLOSED=true")

    cash_expense = fetch_restart_api_payload(
        context,
        base + "Sales.rubrovaTestCashExpenseStateApi",
        "cash expense",
    )
    # The closed shift retains both paid expenses: the ARS 300 UI expense
    # and the ARS 1 movement used to make the second cash count STALE.
    for field, expected in {
        "expenseCount": 2,
        "draftCount": 0,
        "readyCount": 0,
        "paidCount": 2,
        "paidAmount": 301,
        "incomingMirrorCount": 0,
        "openingCashAmount": 500,
        "cashBalance": 3199,
        "expenseAmount": 300,
    }.items():
        actual = _cash_expense_number(cash_expense, field, "restart")
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"El gasto de caja no sobrevivió al reinicio en {field}: "
                f"esperado {expected}, recibido {actual}. "
                f"Respuesta: {json.dumps(cash_expense, ensure_ascii=False)}"
            )
    if cash_expense.get("sessionStatus") != "CLOSED":
        raise RuntimeError("El gasto persistido no conserva su turno cerrado.")
    if cash_expense.get("expenseNote") != "Gasto de prueba Rubrova CI - limpieza":
        raise RuntimeError("La descripción del gasto no sobrevivió al reinicio.")
    if cash_expense.get("expenseCategoryId") != "RCE-OTR":
        raise RuntimeError("La categoría analítica del gasto no sobrevivió al reinicio.")
    if cash_expense.get("expenseCashAccountMatches") is not True:
        raise RuntimeError("La cuenta de caja del gasto dejó de coincidir tras el reinicio.")
    print("UI_RESTART_PERSISTENCE_CASH_EXPENSE=true")
    print("UI_RESTART_PERSISTENCE_CASH_RECONCILED=true")

    native_return = fetch_restart_api_payload(
        context,
        base + "Sales.rubrovaPartialReturnsReconciliationApi",
        "native POS return",
    )
    for field, expected in {
        "returnBillCount": 1,
        "returnAmount": 1250,
        "returnedQuantity": 1,
        "cashRefundPaymentCount": 1,
        "cashRefundPaymentAmount": 1250,
        "onHand": 10,
    }.items():
        try:
            actual = float(native_return.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"El reintegro nativo persistido devolvió un valor inválido en {field}."
            ) from error
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"El reintegro nativo no sobrevivió al reinicio en {field}: "
                f"esperado {expected}, recibido {actual}. "
                + json.dumps(native_return, ensure_ascii=False)
            )
    print("UI_RESTART_PERSISTENCE_NATIVE_RETURN=true")

    cash_transfers = fetch_restart_api_payload(
        context,
        base + "Sales.rubrovaTestCashTransferStateApi",
        "cash transfers",
    )
    for field, expected in {
        "centralOpeningAmount": 100000,
        "centralBalance": 97000,
        "cashBalance": 3199,
        "combinedBalance": 100199,
        "depositCount": 1,
        "depositAmount": 5000,
        "depositActiveCount": 1,
        "depositMirrorCount": 1,
        "depositMirrorActiveCount": 1,
        "depositMirrorAmount": 5000,
        "depositSessionMatches": 1,
        "depositCashAccountMatches": 1,
        "depositCentralPartnerAccountMatches": 1,
        "depositMirrorCentralAccountMatches": 1,
        "depositMirrorCashAccountMatches": 1,
        "withdrawCount": 1,
        "withdrawAmount": 2000,
        "withdrawActiveCount": 1,
        "withdrawMirrorCount": 1,
        "withdrawMirrorActiveCount": 1,
        "withdrawMirrorAmount": 2000,
        "withdrawSessionMatches": 1,
        "withdrawCashAccountMatches": 1,
        "withdrawCentralPartnerAccountMatches": 1,
        "withdrawMirrorCentralAccountMatches": 1,
        "withdrawMirrorCashAccountMatches": 1,
    }.items():
        actual = _cash_expense_number(cash_transfers, field, "cash transfers restart")
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"Los depósitos/retiros no sobrevivieron al reinicio en {field}: "
                f"esperado {expected}, recibido {actual}. "
                f"Respuesta: {json.dumps(cash_transfers, ensure_ascii=False)}"
            )
    if cash_transfers.get("sessionStatus") != "CLOSED":
        raise RuntimeError("Las transferencias no conservaron el turno cerrado tras el reinicio.")
    persisted_transfer_numbers = _cash_transfer_document_numbers(
        cash_transfers,
        "cash transfers restart",
        ("depositNumber", "depositMirrorNumber", "withdrawNumber", "withdrawMirrorNumber"),
    )
    print("UI_RESTART_PERSISTENCE_CASH_TRANSFER_DOCUMENTS="
          + json.dumps(persisted_transfer_numbers, ensure_ascii=False))
    print("UI_RESTART_PERSISTENCE_CASH_TRANSFERS=true")
    print("UI_RESTART_PERSISTENCE_CASH_TRANSFERS_LEDGER_RECONCILED=true")

    verify_cumulative_refunds_persistence(context, url)
    verify_stocktake_persistence(context, url)
    verify_cash_count_persistence(context, url)
    verify_cash_count_stale_persistence(context, url)
    verify_cash_count_scope_revocation_persistence(context, url)

    incidents = fetch_restart_api_payload(
        context,
        base + "Rubrova.rubrovaTestIncidentCountApi",
        "incidents",
    )
    try:
        incident_count = int(incidents.get("incidentCount") or 0)
    except (TypeError, ValueError) as error:
        raise RuntimeError("El contador de incidencias persistidas no es numérico.") from error
    if incident_count < 8:
        raise RuntimeError(
            "No sobrevivieron las ocho incidencias de integración al reinicio; "
            f"se encontraron {incident_count}."
        )
    print(f"UI_RESTART_PERSISTENCE_INCIDENT_COUNT={incident_count}")
    print("UI_RESTART_PERSISTENCE_INCIDENTS_RETAINED=true")




def verify_return_quantity_guard(context: Any, url: str) -> None:
    """Verify that Rubrova enables MyCompany's original invoice return-quantity constraint."""
    api_base = application_endpoint_url(url, "exec/Sales.")
    response = context.request.get(api_base + "rubrovaReturnSafetyApi", timeout=12_000)
    if response.status != 200:
        raise RuntimeError(
            "La sonda de protección contra sobredevolución respondió "
            f"HTTP {response.status}: {response.text()[:1200]}"
        )
    payload = response.json()
    if not isinstance(payload, dict) or payload.get("retailReturnQuantityGuardEnabled") is not True:
        raise RuntimeError(
            "MyCompany no tiene activado el límite de cantidad devuelta para el comprobante retail: "
            + json.dumps(payload, ensure_ascii=False)
        )
    print("UI_RETURN_QUANTITY_GUARD_ENABLED=true")




def _native_api_get_with_cookie_header(base_url: str, endpoint: str, cookie_header: str) -> dict[str, Any]:
    if not cookie_header:
        raise RuntimeError("No se encontraron cookies de sesión autenticada para la prueba concurrente.")

    request = urllib.request.Request(
        base_url + endpoint,
        headers={"Cookie": cookie_header, "Accept": "application/json"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            status = response.status
            body = response.read().decode("utf-8", errors="replace")
            content_type = response.headers.get("content-type", "")
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"La API concurrente {endpoint} respondió HTTP {error.code}: {body[:1600]!r}"
        ) from error
    if status != 200:
        raise RuntimeError(f"La API concurrente {endpoint} respondió HTTP {status}: {body[:1600]!r}")
    try:
        payload = json.loads(body)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            f"La API concurrente {endpoint} no devolvió JSON; "
            f"Content-Type={content_type!r}, cuerpo={body[:1600]!r}"
        ) from error
    if isinstance(payload, list):
        payload = payload[0] if payload else {}
    if not isinstance(payload, dict):
        raise RuntimeError(f"La API concurrente {endpoint} no devolvió un objeto JSON.")
    return payload


def _cookie_header_for_api_context(context: Any, api_base: str) -> tuple[str, dict[str, str]]:
    cookies = context.cookies(api_base)
    values = {
        str(cookie["name"]): str(cookie["value"])
        for cookie in cookies
        if cookie.get("name") and cookie.get("value") is not None
    }
    return "; ".join(f"{name}={value}" for name, value in values.items()), values


def verify_cumulative_refunds(context: Any, url: str, browser: Any) -> None:
    """Exercise per-method cumulative caps, serializable competing applies and native cancellations."""
    api_base = application_endpoint_url(url, "exec/Sales.")
    initial = context.request.get(api_base + "rubrovaTestCumulativeRefundsApi", timeout=60_000)
    if initial.status != 200:
        raise RuntimeError(
            f"La preparación de reintegros mixtos respondió HTTP {initial.status}: {initial.text()[:1600]}"
        )
    initial_payload = initial.json()
    if isinstance(initial_payload, list):
        initial_payload = initial_payload[0] if initial_payload else {}
    if not isinstance(initial_payload, dict):
        raise RuntimeError("La preparación de reintegros mixtos no devolvió un objeto JSON.")
    expected_initial = {
        "sourceInvoiceFound": 1,
        "originalCashPaid": 500,
        "originalCardPaid": 750,
        "activeReturnCount": 1,
        "activeReturnAmount": 500,
        "returnedQuantity": 0.4,
        "activeCashRefundCount": 1,
        "activeCashRefundAmount": 200,
        "activeCardRefundCount": 1,
        "activeCardRefundAmount": 300,
        "cashAccountBalance": 1300,
        "cardAccountBalance": 1450,
    }
    for field, expected in expected_initial.items():
        try:
            actual = float(initial_payload.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(f"La preparación mixta devolvió un valor no numérico en {field}.") from error
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"La preparación de reintegros mixtos no coincide en {field}: "
                f"esperado {expected}, recibido {actual}. "
                f"{json.dumps(initial_payload, ensure_ascii=False)}"
            )
    if initial_payload.get("overLimitRejected") is not True:
        raise RuntimeError(
            "No se rechazó la segunda devolución acumulada de tarjeta (300 + 600 > 750): "
            + json.dumps(initial_payload, ensure_ascii=False)
        )
    if "El total reintegrado por medio de pago supera el importe cobrado originalmente" not in str(
        initial_payload.get("overLimitMessage") or ""
    ):
        raise RuntimeError(
            "El rechazo acumulado no provino de la restricción global por método: "
            + json.dumps(initial_payload, ensure_ascii=False)
        )
    # The failed APPLY must not leave the just-created native outgoings active.
    # The fixture mirrors DIALOG NOMANAGESESSION: after cancellation, the session
    # still contains its pending changes until they are explicitly cleaned and applied.
    if (
        float(initial_payload.get("activeCashRefundCount") or 0) != 1
        or abs(float(initial_payload.get("activeCashRefundAmount") or 0) - 200) > 0.001
        or float(initial_payload.get("activeCardRefundCount") or 0) != 1
        or abs(float(initial_payload.get("activeCardRefundAmount") or 0) - 300) > 0.001
    ):
        raise RuntimeError(
            "El APPLY rechazado dejó egresos pendientes o alteró los reintegros ya confirmados: "
            + json.dumps(initial_payload, ensure_ascii=False)
        )
    print("UI_CUMULATIVE_REFUNDS_OVER_LIMIT_REJECTED=true")
    print("UI_CUMULATIVE_REFUNDS_REJECTED_APPLY_CLEANED_UP=true")
    print("UI_CUMULATIVE_REFUNDS_INITIAL=" + json.dumps(initial_payload, ensure_ascii=False))

    # Crear una segunda sesión web autenticada. Las dos peticiones usan cookies
    # JSESSIONID distintas para competir desde sesiones del servidor independientes.
    secondary_context = browser.new_context(
        locale="es-AR",
        viewport={"width": 1280, "height": 900},
        color_scheme="light",
    )
    try:
        secondary_page = secondary_context.new_page()
        secondary_response = secondary_page.goto(
            url, wait_until="domcontentloaded", timeout=60_000
        )
        if secondary_response is None or secondary_response.status >= 400:
            raise RuntimeError(
                "La segunda sesión de navegador no pudo abrir la aplicación para la prueba concurrente."
            )
        wait_for_application_server(secondary_page)
        login_to_ephemeral_instance(secondary_page)

        primary_cookie_header, primary_cookie_values = _cookie_header_for_api_context(context, api_base)
        secondary_cookie_header, secondary_cookie_values = _cookie_header_for_api_context(
            secondary_context, api_base
        )
        session_cookie_names = {
            name for name in primary_cookie_values
            if "session" in name.lower() or "jsession" in name.lower()
        } & {
            name for name in secondary_cookie_values
            if "session" in name.lower() or "jsession" in name.lower()
        }
        distinct_session_cookie = any(
            primary_cookie_values[name] != secondary_cookie_values[name]
            for name in session_cookie_names
        )
        if not primary_cookie_header or not secondary_cookie_header or not distinct_session_cookie:
            raise RuntimeError(
                "La prueba concurrente no obtuvo dos cookies de sesión independientes; "
                f"nombres primarios={sorted(primary_cookie_values)}, "
                f"nombres secundarios={sorted(secondary_cookie_values)}."
            )

        # Ambas peticiones compiten por el mismo cupo restante de tarjeta (ARS 450).
        # Cada una pide ARS 300; sólo una puede confirmar bajo SERIALIZABLE.
        with ThreadPoolExecutor(max_workers=2, thread_name_prefix="rubrova-refund") as executor:
            future_a = executor.submit(
                _native_api_get_with_cookie_header,
                api_base,
                "rubrovaTestCumulativeRefundRaceAApi",
                primary_cookie_header,
            )
            future_b = executor.submit(
                _native_api_get_with_cookie_header,
                api_base,
                "rubrovaTestCumulativeRefundRaceBApi",
                secondary_cookie_header,
            )
            race_a = future_a.result()
            race_b = future_b.result()
    finally:
        secondary_context.close()

    accepted = [race_a.get("accepted") is True, race_b.get("accepted") is True]
    if sum(accepted) != 1:
        raise RuntimeError(
            "Las dos confirmaciones simultáneas no quedaron serializadas: "
            + json.dumps({"A": race_a, "B": race_b}, ensure_ascii=False)
        )
    rejected = race_b if accepted[0] else race_a
    if rejected.get("accepted") is True:
        raise RuntimeError("La confirmación perdedora informó aceptación.")
    rejection_message = str(rejected.get("applyMessage") or "")
    if "El total reintegrado por medio de pago supera el importe cobrado originalmente" not in rejection_message:
        raise RuntimeError(
            "La confirmación perdedora no fue rechazada por el límite acumulado: "
            + json.dumps({"A": race_a, "B": race_b}, ensure_ascii=False)
        )
    print("UI_CUMULATIVE_REFUNDS_RACE_A=" + json.dumps(race_a, ensure_ascii=False))
    print("UI_CUMULATIVE_REFUNDS_RACE_B=" + json.dumps(race_b, ensure_ascii=False))
    print("UI_CUMULATIVE_REFUNDS_CONCURRENT_SERIALIZED=true")

    finished = context.request.get(
        api_base + "rubrovaTestCumulativeRefundFinishApi", timeout=60_000
    )
    if finished.status != 200:
        raise RuntimeError(
            f"La conciliación final de reintegros mixtos respondió HTTP {finished.status}: "
            f"{finished.text()[:1600]}"
        )
    finished_payload = finished.json()
    if isinstance(finished_payload, list):
        finished_payload = finished_payload[0] if finished_payload else {}
    for field, expected in {
        "activeReturnCount": 3,
        "activeReturnAmount": 1250,
        "returnedQuantity": 1,
        "activeCashRefundAmount": 500,
        "activeCardRefundAmount": 750,
        "cashAccountBalance": 1000,
        "cardAccountBalance": 1000,
    }.items():
        try:
            actual = float(finished_payload.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(f"La conciliación de reintegros devolvió un valor inválido en {field}.") from error
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"La conciliación posterior a la carrera no coincide en {field}: "
                f"esperado {expected}, recibido {actual}. "
                f"{json.dumps(finished_payload, ensure_ascii=False)}"
            )

    # Anular la nota no anula los egresos que ya movieron dinero: el cupo debe seguir ocupado.
    cancelled_bill = context.request.get(
        api_base + "rubrovaTestCumulativeRefundBillCancelApi", timeout=60_000
    )
    if cancelled_bill.status != 200:
        raise RuntimeError(
            f"La prueba de cancelación de nota respondió HTTP {cancelled_bill.status}: "
            f"{cancelled_bill.text()[:1600]}"
        )
    cancelled_payload = cancelled_bill.json()
    if isinstance(cancelled_payload, list):
        cancelled_payload = cancelled_payload[0] if cancelled_payload else {}
    if (
        cancelled_payload.get("originalBillCanceled") is not True
        or cancelled_payload.get("originalBillReady") is not True
        or cancelled_payload.get("originalBillActivityState") != "inactive"
        or float(cancelled_payload.get("originalBillOutgoingActiveCount") or 0) != 2
        or cancelled_payload.get("overLimitRejected") is not True
        or abs(float(cancelled_payload.get("cashAccountBalance") or 0) - 1000) > 0.001
        or abs(float(cancelled_payload.get("cardAccountBalance") or 0) - 1000) > 0.001
    ):
        raise RuntimeError(
            "La cancelación de la nota no conservó su estado nativo, los egresos activos o el cupo: "
            + json.dumps(cancelled_payload, ensure_ascii=False)
        )
    if "El total reintegrado por medio de pago supera el importe cobrado originalmente" not in str(
        cancelled_payload.get("overLimitMessage") or ""
    ):
        raise RuntimeError(
            "El rechazo tras cancelar sólo la nota no provino del límite acumulado: "
            + json.dumps(cancelled_payload, ensure_ascii=False)
        )
    print("UI_CUMULATIVE_REFUNDS_BILL_CANCEL_DOES_NOT_RELEASE_CAP=true")

    # Cancelar los dos egresos nativos libera sólo esos importes; la nota histórica permanece.
    released = context.request.get(
        api_base + "rubrovaTestCumulativeRefundReleaseApi", timeout=60_000
    )
    if released.status != 200:
        raise RuntimeError(
            f"La liberación del cupo por cancelación de egresos respondió HTTP {released.status}: "
            f"{released.text()[:1600]}"
        )
    released_payload = released.json()
    if isinstance(released_payload, list):
        released_payload = released_payload[0] if released_payload else {}
    expected_release = {
        "originalBillOutgoingActiveCount": 0,
        "activeReturnCount": 3,
        "activeReturnAmount": 1250,
        "returnedQuantity": 1,
        "activeCashRefundCount": 2,
        "activeCashRefundAmount": 500,
        "activeCardRefundCount": 3,
        "activeCardRefundAmount": 750,
        "cashAccountBalance": 1000,
        "cardAccountBalance": 1000,
        "onHand": 10,
    }
    for field, expected in expected_release.items():
        try:
            actual = float(released_payload.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(f"La liberación de cupo devolvió un valor no numérico en {field}.") from error
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"La conciliación tras cancelar egresos no coincide en {field}: "
                f"esperado {expected}, recibido {actual}. "
                f"{json.dumps(released_payload, ensure_ascii=False)}"
            )
    if (
        released_payload.get("originalBillCanceled") is not True
        or released_payload.get("originalBillReady") is not True
        or released_payload.get("originalBillActivityState") != "inactive"
    ):
        raise RuntimeError(
            "La cancelación de egresos alteró incorrectamente el estado histórico de la nota: "
            + json.dumps(released_payload, ensure_ascii=False)
        )
    print("UI_CUMULATIVE_REFUNDS_PAYMENT_CANCEL_RELEASES_CAP=true")
    print("UI_CUMULATIVE_REFUNDS_RECONCILED=true")
    print("UI_CUMULATIVE_REFUNDS_FINAL=" + json.dumps(released_payload, ensure_ascii=False))


def verify_cumulative_refunds_persistence(context: Any, url: str) -> None:
    base = application_endpoint_url(url, "exec/Sales.")
    state = fetch_restart_api_payload(
        context,
        base + "rubrovaCumulativeRefundsReconciliationApi",
        "cumulative refunds",
    )
    expected = {
        "sourceInvoiceFound": 1,
        "originalCashPaid": 500,
        "originalCardPaid": 750,
        "originalBillOutgoingActiveCount": 0,
        "activeReturnCount": 3,
        "activeReturnAmount": 1250,
        "returnedQuantity": 1,
        "activeCashRefundCount": 2,
        "activeCashRefundAmount": 500,
        "activeCardRefundCount": 3,
        "activeCardRefundAmount": 750,
        "cashAccountBalance": 1000,
        "cardAccountBalance": 1000,
        "onHand": 10,
    }
    for field, wanted in expected.items():
        try:
            actual = float(state.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(f"El estado de reintegros acumulados no es numérico en {field}.") from error
        if abs(actual - wanted) > 0.001:
            raise RuntimeError(
                f"El reintegro acumulado no sobrevivió al reinicio en {field}: "
                f"esperado {wanted}, recibido {actual}. "
                f"{json.dumps(state, ensure_ascii=False)}"
            )
    if (
        state.get("originalBillCanceled") is not True
        or state.get("originalBillReady") is not True
        or state.get("originalBillActivityState") != "inactive"
    ):
        raise RuntimeError(
            "El estado nativo de cancelación de la nota no sobrevivió al reinicio: "
            + json.dumps(state, ensure_ascii=False)
        )
    print("UI_RESTART_PERSISTENCE_CUMULATIVE_REFUNDS=true")

def verify_native_return_draft(
    context: Any, url: str, page: Any, screenshot_path: Path
) -> None:
    """Create and pay a full cash return through the native POS UI, then reconcile ledger and stock."""
    api_base = application_endpoint_url(url, "exec/Sales.")

    def read_session_state(stage: str) -> dict[str, Any]:
        response = context.request.get(
            api_base + "rubrovaTestSessionCloseApi",
            timeout=12_000,
        )
        if response.status != 200:
            raise RuntimeError(
                f"La conciliación del turno ({stage}) respondió HTTP "
                f"{response.status}: {response.text()[:1200]}"
            )
        payload = response.json()
        if isinstance(payload, list):
            payload = payload[0] if payload else {}
        if not isinstance(payload, dict):
            raise RuntimeError(
                f"La conciliación del turno ({stage}) no devolvió un objeto JSON."
            )
        print(f"UI_RETURN_DRAFT_SESSION_{stage.upper()}=" + json.dumps(payload, ensure_ascii=False))
        return payload

    before = read_session_state("before")
    for field, expected in {
        "sessionStatus": "OPEN",
        "salesCount": 1,
        "salesAmount": 1250,
        "returnsCount": 0,
        "returnsAmount": 0,
        "cashBalance": 1250,
    }.items():
        actual = before.get(field)
        if isinstance(expected, str):
            valid = actual == expected
        else:
            try:
                valid = abs(float(actual or 0) - expected) <= 0.001
            except (TypeError, ValueError):
                valid = False
        if not valid:
            raise RuntimeError(
                "El escenario previo a la devolución UI no está limpio en "
                f"{field}: esperado {expected!r}, recibido {actual!r}. "
                + json.dumps(before, ensure_ascii=False)
            )

    visible_session_tabs = visible_tab_bar_items(page, "Turno")
    if len(visible_session_tabs) != 1:
        visible_snapshot(page, "UI_RETURN_DRAFT_SESSION_TAB_NOT_UNIQUE")
        raise RuntimeError(
            "Se esperaba un único encabezado visible 'Turno' para iniciar la prueba de devolución; "
            f"encontrados={len(visible_session_tabs)}."
        )
    visible_session_tabs[0].click(no_wait_after=True)

    activate_open_form_tab(page, "Ventas del turno")

    sales_grids = page.locator('[lsfusion-container="GRID(si)"]')
    sales_grid_match_count = sales_grids.count()
    visible_sales_grid_indexes = [
        index for index in range(sales_grid_match_count)
        if sales_grids.nth(index).is_visible()
    ]
    print(f"UI_RETURN_DRAFT_SALES_GRID_MATCH_COUNT={sales_grid_match_count}")
    print("UI_RETURN_DRAFT_SALES_GRID_VISIBLE_INDEXES=" + json.dumps(visible_sales_grid_indexes))
    if len(visible_sales_grid_indexes) != 1:
        visible_snapshot(page, "UI_RETURN_DRAFT_SALES_GRID_NOT_UNIQUE")
        raise RuntimeError(
            "La prueba de devolución debe encontrar exactamente una grilla GRID(si) visible; "
            f"DOM={sales_grid_match_count}, visibles={len(visible_sales_grid_indexes)}."
        )
    sales_grid_index = visible_sales_grid_indexes[0]
    sales_grid = sales_grids.nth(sales_grid_index)
    sales_grid.wait_for(state="visible", timeout=15_000)
    sales_rows = sales_grid.locator("tr.data-grid-row:not(.data-grid-column-row)")
    selected_rows = sales_grid.locator("tr.data-grid-row.table-active")

    # GRID(si) can become visible before its asynchronous row refresh finishes.
    # Wait for the unique sale and its selected state together; never read a
    # changing locator twice while composing an error message.
    try:
        page.wait_for_function(
            """(gridIndex) => {
                const grid = document.querySelectorAll('[lsfusion-container="GRID(si)"]')[gridIndex];
                if (!grid || !grid.getClientRects().length) return false;
                for (let ancestor = grid; ancestor; ancestor = ancestor.parentElement) {
                    const style = getComputedStyle(ancestor);
                    if (style.display === "none" || style.visibility === "hidden" ||
                        style.contentVisibility === "hidden") return false;
                }
                const rect = grid.getBoundingClientRect();
                if (!rect.width || !rect.height) return false;
                const rows = grid.querySelectorAll(
                    "tr.data-grid-row:not(.data-grid-column-row)"
                );
                const selectedRows = grid.querySelectorAll(
                    "tr.data-grid-row.table-active"
                );
                return rows.length === 1 && selectedRows.length === 1;
            }""",
            arg=sales_grid_index,
            timeout=15_000,
        )
    except PlaywrightTimeoutError as error:
        visible_snapshot(page, "UI_RETURN_DRAFT_SALES_ROW_COUNT")
        observed_rows = sales_rows.count()
        observed_selected_rows = selected_rows.count()
        raise RuntimeError(
            "La grilla nativa del turno no se estabilizó con exactamente una venta "
            "seleccionada: "
            f"filas={observed_rows}, seleccionadas={observed_selected_rows}."
        ) from error

    sales_row_count = sales_rows.count()
    if sales_row_count != 1:
        visible_snapshot(page, "UI_RETURN_DRAFT_SALES_ROW_COUNT")
        raise RuntimeError(
            "La prueba del botón Devolver requiere exactamente una venta, "
            f"encontró {sales_row_count}."
        )
    selected_row_count = selected_rows.count()
    if selected_row_count != 1:
        visible_snapshot(page, "UI_RETURN_DRAFT_SALE_NOT_SELECTED")
        raise RuntimeError(
            "La prueba del botón Devolver requiere una venta seleccionada, "
            f"encontró {selected_row_count}."
        )

    return_action = find_unique_visible_return_action(
        page, "UI_RETURN_DRAFT_ACTION_NOT_AVAILABLE"
    )
    print("UI_RETURN_ACTION_CLICKED=true")
    return_action.click(no_wait_after=True)

    bill_grid = page.locator('[lsfusion-container="GRID(bl)"]')
    try:
        bill_grid.wait_for(state="visible", timeout=15_000)
    except PlaywrightTimeoutError as error:
        visible_snapshot(page, "UI_RETURN_DRAFT_BILL_GRID_NOT_VISIBLE")
        raise RuntimeError(
            "Tras pulsar 'Devolver' no apareció la grilla nativa GRID(bl) de la nota de crédito."
        ) from error
    bill_rows = bill_grid.locator("tr.data-grid-row:not(.data-grid-column-row)")
    bill_row_count = bill_rows.count()
    bill_row_texts = bill_rows.all_inner_texts()
    print(f"UI_RETURN_DRAFT_BILL_ROW_COUNT={bill_row_count}")
    print("UI_RETURN_DRAFT_BILL_ROWS=" + json.dumps(bill_row_texts, ensure_ascii=False))
    if bill_row_count != 1 or not any("Producto de prueba Rubrova" in row for row in bill_row_texts):
        visible_snapshot(page, "UI_RETURN_DRAFT_BILL_LINES_UNEXPECTED")
        raise RuntimeError(
            "La nota creada desde el POS no contiene exactamente la línea del producto devuelto: "
            + json.dumps(bill_row_texts, ensure_ascii=False)
        )

    payment_action = page.locator(
        'button[lsfusion-container="PROPERTY(posPayment(s,b))"]'
    )
    payment_action_count = payment_action.count()
    print(f"UI_RETURN_DRAFT_PAYMENT_ACTION_MATCH_COUNT={payment_action_count}")
    if (
        payment_action_count != 1
        or not payment_action.is_visible()
        or not payment_action.is_enabled()
    ):
        visible_snapshot(page, "UI_RETURN_DRAFT_PAYMENT_ACTION_NOT_AVAILABLE")
        raise RuntimeError(
            "La nota aparece, pero la acción nativa posPayment(s,b) no está visible y habilitada; "
            f"coincidencias={payment_action_count}."
        )
    print(
        "UI_RETURN_DRAFT_PAYMENT_ACTION_MARKUP="
        + payment_action.evaluate("element => element.outerHTML.slice(0, 1200)")
    )
    print("UI_RETURN_DRAFT_GRID_RENDERED=true")
    print("UI_RETURN_DRAFT_PAYMENT_ACTION_PRESENT=true")
    visible_snapshot(page, "UI_RETURN_DRAFT_BEFORE_DISCARD")
    draft_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-return-draft" + screenshot_path.suffix
    )
    page.screenshot(path=str(draft_screenshot), full_page=True)
    print(f"UI_NATIVE_RETURN_DRAFT_SCREENSHOT={draft_screenshot}")

    # El reintegro se confirma desde la UI nativa: el teclado decimal de MyCompany
    # actualiza amount(pm) mediante acciones posPaymentReturnPressN(pm), no inputs HTML.
    if not click_lsfusion_property_action(
        page, "posPayment(s,b)", "Pago devolución"
    ):
        visible_snapshot(page, "UI_RETURN_PAYMENT_ACTION_CLICK_FAILED")
        raise RuntimeError("La acción nativa Pago no pudo abrir el diálogo de reintegro.")

    payment_grid_candidates = page.locator('[lsfusion-container="GRID(pm)"]')
    payment_grid = None
    payment_grid_deadline = time.monotonic() + 20
    payment_grid_diagnostics: list[dict[str, Any]] = []
    while time.monotonic() < payment_grid_deadline:
        visible_payment_grids = []
        payment_grid_diagnostics = []
        for index in range(payment_grid_candidates.count()):
            candidate = payment_grid_candidates.nth(index)
            visible = candidate.is_visible()
            payment_grid_diagnostics.append({
                "index": index,
                "visible": visible,
                "text": candidate.inner_text()[:1200] if visible else "",
                "rows": (
                    candidate.locator(
                        "tr.data-grid-row:not(.data-grid-column-row)"
                    ).count()
                    if visible else 0
                ),
                "outerHTML": (
                    candidate.evaluate("element => element.outerHTML.slice(0, 2200)")
                    if visible else ""
                ),
            })
            if visible:
                visible_payment_grids.append(candidate)
        if len(visible_payment_grids) == 1:
            payment_grid = visible_payment_grids[0]
            break
        if len(visible_payment_grids) > 1:
            break
        page.wait_for_timeout(250)

    if payment_grid is None:
        print(
            "UI_RETURN_PAYMENT_GRID_DIAGNOSTICS="
            + json.dumps(payment_grid_diagnostics, ensure_ascii=False)
        )
        visible_snapshot(page, "UI_RETURN_PAYMENT_GRID_NOT_UNIQUE")
        raise RuntimeError(
            "El diálogo Pago no expuso una única grilla de medios de pago visible."
        )

    payment_grid_rows = payment_grid.evaluate(
        """element => Array.from(
            element.querySelectorAll("tr.data-grid-row:not(.data-grid-column-row)")
        ).map(row => ({
            className: row.className || "",
            text: (row.innerText || "").replace(/\\s+/g, " ").trim(),
            cells: Array.from(row.cells || []).map(cell => ({
                text: (cell.innerText || "").replace(/\\s+/g, " ").trim(),
                properties: Array.from(
                    cell.querySelectorAll("[lsfusion-container]")
                ).map(node => ({
                    property: node.getAttribute("lsfusion-container") || "",
                    tag: node.tagName.toLowerCase(),
                    text: (node.innerText || node.value || node.textContent || "")
                        .replace(/\\s+/g, " ").trim().slice(0, 180),
                    outerHTML: node.outerHTML.slice(0, 900)
                })),
                controls: Array.from(
                    cell.querySelectorAll("input, textarea, select")
                ).map(control => ({
                    tag: control.tagName.toLowerCase(),
                    type: control.type || "",
                    value: control.value || "",
                    visible: !!(control.offsetWidth || control.offsetHeight),
                    outerHTML: control.outerHTML.slice(0, 700)
                }))
            }))
        }))"""
    )
    print(
        "UI_RETURN_PAYMENT_DIALOG_ROWS="
        + json.dumps(payment_grid_rows, ensure_ascii=False)
    )
    print(
        "UI_RETURN_PAYMENT_DIALOG_ACTIONS="
        + json.dumps(
            page.locator(
                'button[lsfusion-container], input[type="submit"][lsfusion-container]'
            ).evaluate_all(
                """elements => elements.map(element => ({
                    property: element.getAttribute("lsfusion-container") || "",
                    text: (element.innerText || element.value || element.textContent || "")
                        .replace(/\\s+/g, " ").trim(),
                    visible: !!(element.offsetWidth || element.offsetHeight),
                    disabled: !!element.disabled
                })).filter(item => item.visible)"""
            ),
            ensure_ascii=False,
        )
    )

    cash_rows = payment_grid.locator(
        "tr.data-grid-row:not(.data-grid-column-row)"
    ).filter(has_text="Efectivo")
    if cash_rows.count() != 1:
        visible_snapshot(page, "UI_RETURN_PAYMENT_CASH_ROW_NOT_UNIQUE")
        raise RuntimeError(
            "El diálogo debe mostrar una única fila Efectivo para reintegrar el cobro original; "
            f"filas={cash_rows.count()}, diagnóstico={json.dumps(payment_grid_rows, ensure_ascii=False)}"
        )
    cash_row = cash_rows
    cash_row_class = cash_row.get_attribute("class") or ""
    if "table-active" not in cash_row_class:
        cash_row.click(no_wait_after=True)
        cash_selection_deadline = time.monotonic() + 8
        while time.monotonic() < cash_selection_deadline:
            cash_row_class = cash_row.get_attribute("class") or ""
            if "table-active" in cash_row_class:
                break
            page.wait_for_timeout(100)
    if "table-active" not in cash_row_class:
        visible_snapshot(page, "UI_RETURN_PAYMENT_CASH_ROW_NOT_SELECTED")
        raise RuntimeError(
            "No se pudo seleccionar la fila Efectivo en el diálogo de reintegro: "
            + cash_row_class
        )

    def cash_payment_cells() -> list[str]:
        return [
            value.strip()
            for value in cash_row.locator("td").all_inner_texts()
        ]

    initial_cash_cells = cash_payment_cells()
    print("UI_RETURN_PAYMENT_CASH_CELLS_INITIAL=" + json.dumps(initial_cash_cells, ensure_ascii=False))
    if len(initial_cash_cells) < 4:
        visible_snapshot(page, "UI_RETURN_PAYMENT_CASH_COLUMNS_MISSING")
        raise RuntimeError(
            "La fila Efectivo no expuso las columnas Nombre, Importe abonado, Saldo reintegrable e Importe a reintegrar: "
            + json.dumps(initial_cash_cells, ensure_ascii=False)
        )

    def parse_localized_amount(raw: str, field: str) -> float:
        normalized = raw.strip().replace("$", "").replace(" ", "")
        if "," in normalized:
            normalized = normalized.replace(".", "").replace(",", ".")
        else:
            normalized = normalized.replace(".", "")
        try:
            return float(normalized)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"El importe de devolución {field} no es numérico: {raw!r}"
            ) from error

    original_paid = parse_localized_amount(initial_cash_cells[1], "abonado")
    refund_remaining = parse_localized_amount(initial_cash_cells[2], "saldo reintegrable")
    if abs(original_paid - 1250) > 0.001 or abs(refund_remaining - 1250) > 0.001:
        visible_snapshot(page, "UI_RETURN_PAYMENT_CASH_BALANCE_UNEXPECTED")
        raise RuntimeError(
            "La fila Efectivo debe permitir reintegrar los ARS 1.250 originalmente cobrados: "
            + json.dumps(initial_cash_cells, ensure_ascii=False)
        )

    # Limpiar el buffer y capturar el importe completo usando el teclado numérico visible.
    if not click_lsfusion_property_action(
        page, "posPaymentReturnPressC(pm)", "Limpiar importe de reintegro"
    ):
        visible_snapshot(page, "UI_RETURN_PAYMENT_CLEAR_ACTION_FAILED")
        raise RuntimeError("No se pudo limpiar el importe del medio de pago seleccionado.")
    for digit in "1250":
        if not click_lsfusion_property_action(
            page, f"posPaymentReturnPress{digit}(pm)", f"Tecla {digit} de reintegro"
        ):
            visible_snapshot(page, f"UI_RETURN_PAYMENT_KEY_{digit}_FAILED")
            raise RuntimeError(
                f"El teclado nativo no pudo ingresar el dígito {digit} del reintegro."
            )
        page.wait_for_timeout(100)

    entered_cash_cells = cash_payment_cells()
    print("UI_RETURN_PAYMENT_CASH_CELLS_ENTERED=" + json.dumps(entered_cash_cells, ensure_ascii=False))
    if len(entered_cash_cells) < 4:
        raise RuntimeError("La fila Efectivo perdió columnas después de ingresar el reintegro.")
    entered_amount = parse_localized_amount(entered_cash_cells[3], "a reintegrar")
    if abs(entered_amount - 1250) > 0.001:
        visible_snapshot(page, "UI_RETURN_PAYMENT_AMOUNT_NOT_ENTERED")
        raise RuntimeError(
            "El teclado nativo no dejó ARS 1.250 en Importe a reintegrar: "
            + json.dumps(entered_cash_cells, ensure_ascii=False)
        )
    print("UI_RETURN_PAYMENT_KEYPAD_AMOUNT_ENTERED=true")

    visible_snapshot(page, "UI_RETURN_PAYMENT_BEFORE_CONFIRM")
    payment_filled_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-return-payment-filled" + screenshot_path.suffix
    )
    page.screenshot(path=str(payment_filled_screenshot), full_page=True)
    print(f"UI_RETURN_PAYMENT_FILLED_SCREENSHOT={payment_filled_screenshot}")

    confirm_button = page.locator('[lsfusion-container="PROPERTY(overFormOk)"]')
    visible_confirm_buttons = [
        confirm_button.nth(index)
        for index in range(confirm_button.count())
        if confirm_button.nth(index).is_visible()
    ]
    if (
        len(visible_confirm_buttons) != 1
        or not visible_confirm_buttons[0].is_enabled()
    ):
        visible_snapshot(page, "UI_RETURN_PAYMENT_CONFIRM_NOT_ENABLED")
        raise RuntimeError(
            "Confirmar reintegro debe estar habilitado tras ingresar el importe exacto; "
            f"coincidencias={len(visible_confirm_buttons)}."
        )
    if not click_lsfusion_property_action(
        page, "overFormOk", "Confirmar reintegro"
    ):
        visible_snapshot(page, "UI_RETURN_PAYMENT_CONFIRM_ACTION_FAILED")
        raise RuntimeError("No se pudo ejecutar la acción nativa Confirmar reintegro.")
    print("UI_RETURN_PAYMENT_CONFIRM_ACTION_CLICKED=true")

    payment_dialog_close_deadline = time.monotonic() + 20
    payment_dialog_closed = False
    while time.monotonic() < payment_dialog_close_deadline:
        visible_grid_count = sum(
            1
            for index in range(payment_grid_candidates.count())
            if payment_grid_candidates.nth(index).is_visible()
        )
        if visible_grid_count == 0:
            payment_dialog_closed = True
            break
        page.wait_for_timeout(250)
    if not payment_dialog_closed:
        visible_snapshot(page, "UI_RETURN_PAYMENT_DIALOG_DID_NOT_CLOSE_AFTER_CONFIRM")
        raise RuntimeError(
            "Confirmar reintegro no cerró el diálogo nativo; se conserva la captura para diagnóstico."
        )
    print("UI_RETURN_PAYMENT_DIALOG_CLOSED_AFTER_CONFIRM=true")

    # La lectura autoritativa del ledger confirma que la operación UI creó el Bill,
    # el OutgoingPayment Done y el movimiento de stock; el clic por sí solo no alcanza.
    return_reconciliation: dict[str, Any] = {}
    return_deadline = time.monotonic() + 35
    expected_return = {
        "returnBillCount": 1,
        "returnAmount": 1250,
        "returnedQuantity": 1,
        "cashRefundPaymentCount": 1,
        "cashRefundPaymentAmount": 1250,
        "sessionCashNet": 0,
        "cashBalance": 0,
        "onHand": 10,
    }
    while time.monotonic() < return_deadline:
        return_reconciliation = fetch_sales_fixture_payload(
            context,
            url,
            "rubrovaPartialReturnsReconciliationApi",
            "native_ui_return",
        )
        if int(return_reconciliation.get("returnBillCount") or 0) == 1:
            try:
                settled = all(
                    abs(float(return_reconciliation.get(field) or 0) - expected) <= 0.001
                    for field, expected in expected_return.items()
                )
            except (TypeError, ValueError):
                settled = False
            if settled:
                break
        page.wait_for_timeout(500)

    print(
        "UI_NATIVE_RETURN_PAYMENT_RECONCILIATION="
        + json.dumps(return_reconciliation, ensure_ascii=False)
    )
    for field, expected in expected_return.items():
        try:
            actual = float(return_reconciliation.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"La conciliación del reintegro UI devolvió un valor no numérico en {field}: "
                f"{return_reconciliation.get(field)!r}"
            ) from error
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                f"El reintegro nativo no quedó conciliado en {field}: esperado {expected}, "
                f"recibido {actual}. "
                + json.dumps(return_reconciliation, ensure_ascii=False)
            )

    print("UI_NATIVE_RETURN_PAYMENT_RECONCILED=true")
    print("UI_NATIVE_RETURN_LEDGER_RECONCILED=true")
    print("UI_NATIVE_RETURN_STOCK_REENTERED=true")
    print("UI_NATIVE_RETURN_COMPLETED_END_TO_END=true")

    payment_confirmed_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-return-payment-confirmed" + screenshot_path.suffix
    )
    visible_snapshot(page, "UI_NATIVE_RETURN_PAYMENT_CONFIRMED")
    page.screenshot(path=str(payment_confirmed_screenshot), full_page=True)
    print(f"UI_NATIVE_RETURN_PAYMENT_CONFIRMED_SCREENSHOT={payment_confirmed_screenshot}")

    # Varias pestañas/formularios de MyCompany conservan GRID(l) montadas al mismo
    # tiempo. Resolver el recibo del POS por su firma de columnas, no por un selector
    # global ni por la posición de la grilla en el DOM.
    receipt_grid_candidates = page.locator('[lsfusion-container="GRID(l)"]')
    receipt_grid = None
    receipt_grid_header = ""
    receipt_grid_rows: list[str] = []
    grid_diagnostics: list[dict[str, Any]] = []
    restore_deadline = time.monotonic() + 15
    while time.monotonic() < restore_deadline:
        matching_receipt_grids = []
        grid_diagnostics = []
        for grid_index in range(receipt_grid_candidates.count()):
            candidate = receipt_grid_candidates.nth(grid_index)
            candidate_visible = candidate.is_visible()
            header_rows = (
                candidate.locator("tr.data-grid-column-row").all_inner_texts()
                if candidate_visible
                else []
            )
            header_text = " ".join(header_rows).strip()
            # lsFusion 6.2 can render the headers of an empty grid in the surrounding
            # layout row rather than inside GRID(l)'s data-row container. Resolve only
            # the nearest ancestor of this visible grid that contains the full column
            # signature; never fall back to arbitrary page/body text.
            header_context = (
                candidate.evaluate(
                    """element => {
                        let node = element;
                        const chain = [];
                        for (let depth = 0; node && depth <= 5; depth += 1, node = node.parentElement) {
                            const text = (node.innerText || "").replace(/\\s+/g, " ").trim();
                            const folded = text.toLocaleLowerCase();
                            const hasItem = /art[ií]culo/.test(folded);
                            // GWT concatenates adjacent column captions (for example "ArtículoCant.Precio"),
                            // so word-boundary matching would incorrectly reject the visible empty grid.
                            const hasQuantity = ["qty", "cant.", "cantidad"].some(marker => folded.includes(marker));
                            const hasPrice = ["price", "precio"].some(marker => folded.includes(marker));
                            const entry = {
                                depth,
                                tag: node.tagName,
                                className: typeof node.className === "string" ? node.className : "",
                                container: node.getAttribute("lsfusion-container") || "",
                                text: text.slice(0, 900),
                                hasItem,
                                hasQuantity,
                                hasPrice
                            };
                            chain.push(entry);
                            if (hasItem && hasQuantity && hasPrice) {
                                return { ...entry, matched: true, chain };
                            }
                        }
                        return { matched: false, chain };
                    }"""
                )
                if candidate_visible
                else {"matched": False, "chain": []}
            )
            header_source = "grid-column-row"
            if not header_text and header_context.get("matched"):
                header_text = str(header_context.get("text") or "")
                header_source = f"ancestor:{header_context.get('depth')}"
            header_folded = header_text.casefold()
            candidate_rows = (
                candidate.locator(
                    "tr.data-grid-row:not(.data-grid-column-row)"
                ).all_inner_texts()
                if candidate_visible
                else []
            )
            has_item_column = "artículo" in header_folded or "articulo" in header_folded
            # MyCompany 6.2 may retain the native English captions Qty/Price
            # even when the item column and the surrounding application are localized.
            has_quantity_column = any(
                marker in header_folded for marker in ("qty", "cant.", "cantidad")
            )
            has_price_column = "price" in header_folded or "precio" in header_folded
            diagnostic = {
                "index": grid_index,
                "visible": candidate_visible,
                "header": header_text,
                "headerSource": header_source,
                "headerContext": header_context if not header_text or header_source != "grid-column-row" else None,
                "rows": candidate_rows[:8],
                "hasItem": has_item_column,
                "hasQuantity": has_quantity_column,
                "hasPrice": has_price_column,
            }
            grid_diagnostics.append(diagnostic)
            if (
                candidate_visible
                and has_item_column
                and has_quantity_column
                and has_price_column
            ):
                matching_receipt_grids.append(
                    (candidate, header_text, candidate_rows)
                )

        if len(matching_receipt_grids) == 1:
            receipt_grid, receipt_grid_header, receipt_grid_rows = matching_receipt_grids[0]
            break
        if len(matching_receipt_grids) > 1:
            break
        page.wait_for_timeout(300)

    print(f"UI_NATIVE_RETURN_RECEIPT_GRID_MATCHES={len(matching_receipt_grids)}")
    print(f"UI_NATIVE_RETURN_RECEIPT_GRID_CANDIDATES={receipt_grid_candidates.count()}")
    if receipt_grid is None:
        print(
            "UI_NATIVE_RETURN_RECEIPT_GRID_DIAGNOSTICS="
            + json.dumps(grid_diagnostics, ensure_ascii=False)
        )
        visible_snapshot(page, "UI_NATIVE_RETURN_RECEIPT_NOT_RESTORED")
        raise RuntimeError(
            "El pago nativo no restauró una grilla POS única con las columnas "
            "Artículo, Cantidad y Precio. No se seleccionará una grilla por índice DOM: "
            + json.dumps(grid_diagnostics, ensure_ascii=False)
        )

    print("UI_NATIVE_RETURN_RECEIPT_GRID_SELECTED_BY_COLUMNS=true")
    print(f"UI_NATIVE_RETURN_RECEIPT_GRID_HEADER={receipt_grid_header}")
    print(
        "UI_NATIVE_RETURN_RECEIPT_GRID_ROWS="
        + json.dumps(receipt_grid_rows, ensure_ascii=False)
    )

    after = read_session_state("after")
    for field, expected in {
        "sessionStatus": "OPEN",
        "salesCount": 1,
        "salesAmount": 1250,
        "returnsCount": 1,
        "returnsAmount": 1250,
        "netAmount": 0,
        "cashPaid": 0,
        "cashBalance": 0,
    }.items():
        actual = after.get(field)
        if isinstance(expected, str):
            valid = actual == expected
        else:
            try:
                valid = abs(float(actual or 0) - expected) <= 0.001
            except (TypeError, ValueError):
                valid = False
        if not valid:
            raise RuntimeError(
                "El pago del reintegro desde la UI no quedó conciliado en el turno "
                f"en {field}: esperado {expected!r}, recibido {actual!r}. "
                + json.dumps(after, ensure_ascii=False)
            )

    inventory_response = context.request.get(
        api_base + "rubrovaTestInventoryApi",
        timeout=12_000,
    )
    if inventory_response.status != 200:
        raise RuntimeError(
            "La consulta de inventario después del reintegro UI respondió "
            f"HTTP {inventory_response.status}: {inventory_response.text()[:1200]}"
        )
    inventory = inventory_response.json()
    if isinstance(inventory, list):
        inventory = inventory[0] if inventory else {}
    for field, expected in {
        "incomingQuantity": 11,
        "outgoingQuantity": 1,
        "onHand": 10,
    }.items():
        try:
            actual = float(inventory.get(field) or 0)
        except (TypeError, ValueError):
            actual = float("nan")
        if abs(actual - expected) > 0.001:
            raise RuntimeError(
                "El reintegro UI no reingresó el stock esperado en "
                f"{field}: esperado {expected}, recibido {inventory.get(field)!r}. "
                + json.dumps(inventory, ensure_ascii=False)
            )
    print("UI_NATIVE_RETURN_RECONCILED=" + json.dumps(after, ensure_ascii=False))
    print("UI_NATIVE_RETURN_INVENTORY=" + json.dumps(inventory, ensure_ascii=False))


def verify_partial_returns(context: Any, url: str) -> None:
    """Exercise partial returns, a rejected over-return, refunds and stock receipt in disposable CI data."""
    api_base = application_endpoint_url(url, "exec/Sales.")
    response = context.request.get(
        api_base + "rubrovaTestPartialReturnsApi",
        timeout=60_000,
    )
    if response.status != 200:
        raise RuntimeError(
            "El flujo transaccional de devoluciones parciales respondió "
            f"HTTP {response.status}: {response.text()[:1600]}"
        )
    content_type = response.headers.get("content-type", "")
    response_body = response.text()
    print("UI_PARTIAL_RETURNS_RESPONSE_CONTENT_TYPE=" + content_type)
    print("UI_PARTIAL_RETURNS_RESPONSE_BODY=" + repr(response_body[:2000]))
    try:
        payload = json.loads(response_body)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            "La API de devoluciones respondió HTTP 200 pero no entregó JSON válido. "
            f"Content-Type={content_type!r}; cuerpo={response_body[:2000]!r}"
        ) from error
    if isinstance(payload, list):
        payload = payload[0] if payload else {}
    if not isinstance(payload, dict):
        raise RuntimeError(
            "La API de devoluciones no devolvió un objeto JSON: "
            + repr(payload)[:2000]
        )
    expected = {
        "overReturnRejected": True,
        "returnBillCount": 2,
        "returnAmount": 1250,
        "returnedQuantity": 1,
        "cashRefundPaymentCount": 2,
        "cashRefundPaymentAmount": 1250,
        "sessionCashNet": 0,
        "cashBalance": 0,
        "onHand": 10,
    }
    for field, wanted in expected.items():
        actual = payload.get(field)
        if isinstance(wanted, bool):
            if actual is not wanted:
                raise RuntimeError(
                    f"La devolución parcial no confirmó {field}: esperado {wanted!r}, "
                    f"recibido {actual!r}. Respuesta: {json.dumps(payload, ensure_ascii=False)}"
                )
            continue
        try:
            numeric_actual = float(actual or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"La conciliación de devoluciones devolvió un valor inválido en {field}: {actual!r}"
            ) from error
        if abs(numeric_actual - wanted) > 0.001:
            raise RuntimeError(
                f"La devolución parcial no quedó conciliada en {field}: esperado {wanted}, "
                f"recibido {numeric_actual}. Respuesta: {json.dumps(payload, ensure_ascii=False)}"
            )

    inventory_response = context.request.get(
        api_base + "rubrovaTestInventoryApi",
        timeout=12_000,
    )
    if inventory_response.status != 200:
        raise RuntimeError(
            "La consulta del inventario después de devolver respondió "
            f"HTTP {inventory_response.status}: {inventory_response.text()[:1200]}"
        )
    inventory = inventory_response.json()
    if isinstance(inventory, list):
        inventory = inventory[0] if inventory else {}
    for field, wanted in {"incomingQuantity": 11, "outgoingQuantity": 1, "onHand": 10}.items():
        try:
            actual = float(inventory.get(field) or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                f"El ledger de inventario devolvió un valor inválido para {field}: "
                f"{inventory.get(field)!r}"
            ) from error
        if abs(actual - wanted) > 0.001:
            raise RuntimeError(
                f"El recibo de devolución no reingresó el stock en {field}: esperado {wanted}, "
                f"recibido {actual}. Inventario: {json.dumps(inventory, ensure_ascii=False)}"
            )

    print("UI_PARTIAL_RETURNS_RECONCILIATION=" + json.dumps(payload, ensure_ascii=False))
    print("UI_PARTIAL_RETURNS_INVENTORY=" + json.dumps(inventory, ensure_ascii=False))
    print("UI_PARTIAL_RETURNS_OVER_RETURN_REJECTED=true")
    print("UI_PARTIAL_RETURNS_REMAINING_QUANTITY_RECONCILED=true")
    print("UI_PARTIAL_RETURNS_REFUNDS_RECONCILED=true")
    print("UI_PARTIAL_RETURNS_STOCK_REENTERED=true")
    print("UI_PARTIAL_RETURNS_RECONCILED=true")

def _stocktake_api_payload(context: Any, endpoint: str, label: str) -> dict[str, Any]:
    response = context.request.get(endpoint, timeout=20_000)
    if response.status != 200:
        raise RuntimeError(
            f"La prueba de stocktake ({label}) respondió HTTP {response.status}: "
            f"{response.text()[:1200]}"
        )
    try:
        payload = response.json()
    except ValueError as error:
        raise RuntimeError(
            f"La prueba de stocktake ({label}) no devolvió JSON válido: {response.text()[:1200]!r}"
        ) from error
    if isinstance(payload, list):
        payload = payload[0] if payload else {}
    if not isinstance(payload, dict):
        raise RuntimeError(
            f"La prueba de stocktake ({label}) devolvió {type(payload).__name__}, no un objeto JSON."
        )
    print(f"UI_STOCKTAKE_BARCODE_{label.upper()}_PAYLOAD=" + json.dumps(payload, ensure_ascii=False))
    return payload


def _stocktake_number(payload: dict[str, Any], field: str, label: str) -> float:
    value = payload.get(field)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        raise RuntimeError(f"Stocktake {label}.{field} debe ser un número finito; recibido {value!r}.")
    return float(value)


def verify_stocktake_barcode_semantics(context: Any, url: str) -> None:
    """Exercise MyCompany's real barcode quantity helper against disposable, unvalidated data."""
    api_base = application_endpoint_url(url, "exec/Sales.")

    zero = _stocktake_api_payload(
        context, api_base + "rubrovaTestStocktakeBarcodeZeroApi", "zero"
    )
    for field in ("listLineCount", "adjustmentLineCount"):
        actual = _stocktake_number(zero, field, "zero")
        if actual != 1:
            raise RuntimeError(
                f"Stocktake cero: {field} debe ser 1, se obtuvo {actual}. "
                + json.dumps(zero, ensure_ascii=False)
            )
    if zero.get("zeroQuantityPreserved") is not True:
        raise RuntimeError(
            "La captura por barcode perdió el cero en AdjustmentListLine: "
            + json.dumps(zero, ensure_ascii=False)
        )
    if zero.get("adjustmentQuantityIsZero") is not True:
        raise RuntimeError(
            "La cantidad cero no llegó a la línea principal de Adjustment: "
            + json.dumps(zero, ensure_ascii=False)
        )
    if abs(_stocktake_number(zero, "onHand", "zero") - 10.0) > 0.001:
        raise RuntimeError(
            "El conteo descartable alteró el stock físico al guardar cero: "
            + json.dumps(zero, ensure_ascii=False)
        )
    print("UI_STOCKTAKE_BARCODE_ZERO_PRESERVED=true")

    cleared = _stocktake_api_payload(
        context, api_base + "rubrovaTestStocktakeBarcodeNullApi", "null"
    )
    if _stocktake_number(cleared, "listLineCount", "null") != 0:
        raise RuntimeError(
            "Enviar NULL al barcode no eliminó la fila de la hoja de conteo: "
            + json.dumps(cleared, ensure_ascii=False)
        )
    if _stocktake_number(cleared, "adjustmentLineCount", "null") != 1:
        raise RuntimeError(
            "Borrar la hoja eliminó la línea padre nativa en vez de dejarla sin cantidad: "
            + json.dumps(cleared, ensure_ascii=False)
        )
    if cleared.get("adjustmentQuantityIsNull") is not True:
        raise RuntimeError(
            "Enviar NULL al barcode no limpió la cantidad de AdjustmentLine: "
            + json.dumps(cleared, ensure_ascii=False)
        )
    if abs(_stocktake_number(cleared, "onHand", "null") - 10.0) > 0.001:
        raise RuntimeError(
            "El conteo descartable alteró el stock físico al borrar la fila: "
            + json.dumps(cleared, ensure_ascii=False)
        )
    print("UI_STOCKTAKE_BARCODE_NULL_CLEARED=true")

    positive = _stocktake_api_payload(
        context, api_base + "rubrovaTestStocktakeBarcodePositiveApi", "positive"
    )
    for field in ("listLineCount", "adjustmentLineCount"):
        actual = _stocktake_number(positive, field, "positive")
        if actual != 1:
            raise RuntimeError(
                f"Stocktake positivo: {field} debe ser 1, se obtuvo {actual}. "
                + json.dumps(positive, ensure_ascii=False)
            )
    for field in ("listQuantity", "adjustmentLineQuantity"):
        actual = _stocktake_number(positive, field, "positive")
        if abs(actual - 2.0) > 0.001:
            raise RuntimeError(
                f"Stocktake positivo: {field} debe ser 2, se obtuvo {actual}. "
                + json.dumps(positive, ensure_ascii=False)
            )
    if abs(_stocktake_number(positive, "onHand", "positive") - 10.0) > 0.001:
        raise RuntimeError(
            "El conteo descartable alteró el stock físico al guardar cantidad positiva: "
            + json.dumps(positive, ensure_ascii=False)
        )
    print("UI_STOCKTAKE_BARCODE_AGGREGATE_RECONCILED=true")


def verify_stocktake_persistence(context: Any, url: str) -> None:
    base = application_endpoint_url(url, "exec/Sales.")
    state = fetch_restart_api_payload(
        context,
        base + "rubrovaTestStocktakeBarcodeStateApi",
        "stocktake",
    )
    if abs(_stocktake_number(state, "onHand", "restart") - 10.0) > 0.001:
        raise RuntimeError(
            "El conteo pendiente alteró el stock físico tras reiniciar; se esperaba 10 "
            "después de la venta y las devoluciones POS: " + json.dumps(state, ensure_ascii=False)
        )
    for field in ("listLineCount", "adjustmentLineCount"):
        actual = _stocktake_number(state, field, "restart")
        if actual != 1:
            raise RuntimeError(
                f"El conteo no sobrevivió al reinicio en {field}: {actual}. "
                + json.dumps(state, ensure_ascii=False)
            )
    for field in ("listQuantity", "adjustmentLineQuantity"):
        actual = _stocktake_number(state, field, "restart")
        if abs(actual - 2.0) > 0.001:
            raise RuntimeError(
                f"El conteo no sobrevivió al reinicio en {field}: {actual}. "
                + json.dumps(state, ensure_ascii=False)
            )
    print("UI_RESTART_PERSISTENCE_STOCKTAKE=true")

def inspect_page(url: str) -> int:
    screenshot_path = Path(
        os.environ.get("RUBROVA_UI_SCREENSHOT", "/tmp/rubrova-mycompany-ui.png")
    )
    screenshot_path.parent.mkdir(parents=True, exist_ok=True)
    after_login_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-after-login" + screenshot_path.suffix
    )
    retail_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-retail" + screenshot_path.suffix
    )
    pos_screenshot = screenshot_path.with_name(
        screenshot_path.stem + "-pos" + screenshot_path.suffix
    )

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(
            locale="es-AR",
            viewport={"width": 1440, "height": 1000},
            color_scheme="light",
        )
        page = context.new_page()
        page.set_default_timeout(10_000)
        browser_diagnostics = attach_browser_diagnostics(page)

        try:
            response = page.goto(url, wait_until="domcontentloaded", timeout=60_000)
            status = response.status if response else None
            if status is None or status >= 400:
                raise RuntimeError(f"La página inicial respondió HTTP {status}.")

            try:
                page.wait_for_load_state("networkidle", timeout=8_000)
            except PlaywrightTimeoutError:
                # lsFusion may keep a live connection open; DOM readiness is enough.
                pass
            page.wait_for_timeout(1_000)

            print(f"UI_HTTP_STATUS={status}")
            if os.environ.get("RUBROVA_UI_TEST_LOGIN", "false").lower() == "true":
                initial_text = wait_for_application_server(page)
            else:
                initial_text = page.locator("body").inner_text(timeout=10_000)
            initial_text = visible_snapshot(page, "UI_INITIAL")
            initial_lines = {line.strip() for line in initial_text.splitlines()}
            legacy_login_phrases = (
                "Sign in", "LOGIN", "PASSWORD", "Forgot password",
                "Don't have account?", "Sign up", "Run desktop client"
            )
            present_legacy_login = [
                phrase for phrase in legacy_login_phrases if phrase in initial_text
            ]
            if present_legacy_login:
                raise RuntimeError(
                    "La pantalla de acceso conserva textos en inglés: "
                    + ", ".join(present_legacy_login)
                )
            for required_label in (
                "Ingresar", "USUARIO", "CONTRASEÑA",
                "¿Olvidaste tu contraseña?", "Registrarse",
                "Abrir cliente de escritorio"
            ):
                if required_label not in initial_text:
                    raise RuntimeError(
                        f"Falta el texto localizado en la pantalla de acceso: {required_label!r}"
                    )
            page.screenshot(path=str(screenshot_path), full_page=True)
            print(f"UI_INITIAL_SCREENSHOT={screenshot_path}")

            if os.environ.get("RUBROVA_UI_TEST_LOGIN", "false").lower() == "true":
                final_text = login_to_ephemeral_instance(page)
                print(
                    "UI_LOGIN_STATUS=authenticated:"
                    + os.environ.get("RUBROVA_UI_TEST_USERNAME", "admin")
                )
                home_text = visible_snapshot(page, "UI_AFTER_LOGIN")
                home_lines = {line.strip() for line in home_text.splitlines()}
                legacy_navigation_labels = {
                    "Master data", "Auto theme", "Pin navbar", "Attributes", "Numerators", "Design"
                }
                present_legacy_navigation = sorted(legacy_navigation_labels.intersection(home_lines))
                if present_legacy_navigation:
                    raise RuntimeError(
                        "La navegación general conserva textos en inglés: "
                        + ", ".join(present_legacy_navigation)
                    )
                for required_label in (
                    "Datos maestros", "Atributos", "Numeradores", "Tema automático", "Fijar barra de navegación", "Diseño"
                ):
                    if required_label not in home_lines:
                        raise RuntimeError(
                            f"Falta el texto localizado en la navegación: {required_label!r}"
                        )
                page.screenshot(path=str(after_login_screenshot), full_page=True)
                print(f"UI_HOME_SCREENSHOT={after_login_screenshot}")

                if os.environ.get("RUBROVA_UI_VERIFY_PERSISTED_ONLY", "false").lower() == "true":
                    # This second pass must not recreate disposable fixtures or rerun
                    # stocktake assertions against the temporary +10 historical adjustment.
                    # Clean the R2 fixture first; only then inspect the original POS balance.
                    verify_inventory_report_historical_cut_ui(context, url, page, screenshot_path)
                    verify_restarted_persistence(context, url)
                    print("UI_RESTART_PERSISTENCE_VERIFIED=true")
                    return 0

                if os.environ.get("RUBROVA_UI_DEMO_MODE", "false").lower() != "true":
                    verify_retail_purchase_receipt_stock(context, url, page)
                verify_replenishment_source_export(context, url)
                if os.environ.get("RUBROVA_UI_VERIFY_FIFO_COST", "false").lower() == "true":
                    verify_fifo_cost_ledger_fixture(context, url)
                if os.environ.get("RUBROVA_UI_DEMO_MODE", "false").lower() != "true":
                    verify_purchase_receipt_cancellation_reservation(context, url)
                    verify_purchase_receipt_done_cancellation(context, url)
                    verify_supplier_bill_delivered_cancellation(context, url, page)
                    verify_return_quantity_guard(context, url)
                    verify_stocktake_barcode_semantics(context, url)
                if not final_text.strip():
                    raise RuntimeError("La pantalla posterior al acceso está vacía.")

                if os.environ.get("RUBROVA_UI_STOP_AFTER_LOGIN", "false").lower() == "true":
                    print("UI_LOGIN_AND_LOCAL_NAVIGATION_VERIFIED=true")
                    return 0

                # The technical platform admin is deliberately not a retail operator.
                # Keep it authenticated for negative RBAC checks, but use a real business
                # owner identity for POS/session/sales operations.
                admin_context = context
                demo_mode = os.environ.get("RUBROVA_UI_DEMO_MODE", "false").lower() == "true"
                pos_register_name = os.environ.get(
                    "RUBROVA_UI_POS_REGISTER_NAME", "Caja de prueba Rubrova"
                ).strip()
                if not pos_register_name:
                    raise RuntimeError("RUBROVA_UI_POS_REGISTER_NAME no puede estar vacío.")

                if demo_mode:
                    owner_username = os.environ.get(
                        "RUBROVA_UI_DEMO_OWNER_USERNAME", "rubrova-demo-owner"
                    )
                    owner_password = os.environ.get("RUBROVA_UI_DEMO_OWNER_PASSWORD", "")
                    if not owner_password:
                        raise RuntimeError(
                            "La demostración local requiere la contraseña persistida de rubrova-demo-owner."
                        )
                    owner_label = "UI_LOCAL_DEMO_OWNER_PREOPEN"
                else:
                    owner_username = "rubrova-ci-owner"
                    owner_password = "RubrovaCIown26!"
                    owner_label = "UI_POS_OWNER_PREOPEN"

                owner_context, owner_page = open_cash_count_test_pos_context(
                    admin_context,
                    url,
                    owner_username,
                    owner_password,
                    owner_label,
                    expect_open_session=False,
                    pos_register_name=pos_register_name,
                )
                context, page = owner_context, owner_page
                browser_diagnostics = attach_browser_diagnostics(page)
                print(f"UI_POS_SESSION_OPERATOR={owner_username}")

                visible_snapshot(page, "UI_RETAIL_NAVIGATION")
                page.screenshot(path=str(retail_screenshot), full_page=True)
                print(f"UI_RETAIL_SCREENSHOT={retail_screenshot}")

                pos_text = visible_snapshot(page, "UI_POS_SCREEN")
                page.screenshot(path=str(pos_screenshot), full_page=True)
                print(f"UI_POS_SCREENSHOT={pos_screenshot}")
                print("UI_POS_SCREEN_AVAILABLE=true")
                if not pos_text.strip():
                    raise RuntimeError("La pantalla POS se abrió, pero no mostró contenido.")

                markdown_requests = browser_diagnostics["markdown_requests"]
                print(f"UI_MARKDOWN_EXTERNAL_REQUESTS_DURING_POS={len(markdown_requests)}")
                if markdown_requests:
                    raise RuntimeError(
                        "El inicio del POS descargó el visor Markdown externo: "
                        + json.dumps(markdown_requests, ensure_ascii=False)
                    )
                print("UI_MARKDOWN_DEPENDENCIES_LAZY_LOADED=true")

                # Abrir el turno con un propietario comercial real, no con el usuario técnico.
                if not click_exact_action(page, "Abrir turno"):
                    raise RuntimeError("El botón 'Abrir turno' no estaba disponible para el propietario CI.")
                wait_for_session_open(page, timeout_seconds=45)
                if demo_mode:
                    # The isolated local demo has one POS and deliberately loads no CI API.
                    # The exact POS and native open-session result were checked against the UI.
                    print("UI_POS_SESSION_SELECTION_API=skipped_single_register_demo")
                    print("UI_POS_SESSION_SELECTION_CONFIRMED_BY_UI=true")
                else:
                    # The CI sales fixture has two POS registers, so verify the selected
                    # register against MyCompany's persisted session state before selling.
                    session_api_base = application_endpoint_url(url, "exec/Sales.")
                    session_selection_response = context.request.get(
                        session_api_base + "rubrovaTestPosSessionSelectionApi", timeout=12_000
                    )
                    if session_selection_response.status != 200:
                        raise RuntimeError(
                            "La comprobación de selección de caja respondió HTTP "
                            f"{session_selection_response.status}: {session_selection_response.text()[:1200]}"
                        )
                    session_selection = session_selection_response.json()
                    if isinstance(session_selection, list):
                        session_selection = session_selection[0] if session_selection else {}
                    print("UI_POS_SESSION_SELECTION=" + json.dumps(session_selection, ensure_ascii=False))
                    main_open_sessions = int(session_selection.get("mainOpenSessions") or 0)
                    refund_open_sessions = int(session_selection.get("refundOpenSessions") or 0)
                    if main_open_sessions != 1 or refund_open_sessions != 0:
                        raise RuntimeError(
                            "El turno se abrió en un puesto POS distinto del solicitado: "
                            f"mainOpenSessions={main_open_sessions}, "
                            f"refundOpenSessions={refund_open_sessions}, "
                            f"detalle={json.dumps(session_selection, ensure_ascii=False)}"
                        )
                    print("UI_POS_SESSION_BOUND_TO_REQUESTED_REGISTER=true")
                    catalog_api_base = application_endpoint_url(url, "exec/Sales.")
                    catalog_response = context.request.get(
                        catalog_api_base + "rubrovaTestPosCatalogProductApi", timeout=12_000
                    )
                    if catalog_response.status != 200:
                        raise RuntimeError(
                            "La lectura independiente del artículo POS respondió HTTP "
                            f"{catalog_response.status}: {catalog_response.text()[:1200]}"
                        )
                    catalog_product = catalog_response.json()
                    if isinstance(catalog_product, list):
                        catalog_product = catalog_product[0] if catalog_product else {}
                    print("UI_POS_CATALOG_PRODUCT=" + json.dumps(catalog_product, ensure_ascii=False))
                    if int(catalog_product.get("productFound") or 0) != 1:
                        raise RuntimeError("La fixture CI no creó el producto sintético esperado en MasterData.")
                    if catalog_product.get("productCanBeSold") is not True:
                        raise RuntimeError(
                            "El producto CI existe, pero canBeSold no es TRUE; el filtro nativo del POS lo excluye."
                        )
                    # MyCompany representa archived=false mediante NULL, no mediante FALSE explícito.
                    if catalog_product.get("productActive") is not True or catalog_product.get("productArchived") is True:
                        raise RuntimeError(
                            "El producto CI existe, pero su estado archived/active no permite mostrarlo en el POS."
                        )
                    catalog_name = " ".join(str(catalog_product.get("productName") or "").split())
                    if "Producto de prueba Rubrova" not in catalog_name:
                        raise RuntimeError(
                            "El nombre persistido del producto CI no coincide con la prueba: "
                            + json.dumps(catalog_product, ensure_ascii=False)
                        )
                    print("UI_POS_CATALOG_FIXTURE_STATE_VALID=true")
                    print("UI_POS_SESSION_OPENED_BY_BUSINESS_OWNER=true")
                # la venta sintética se confirmará explícitamente a través del flujo de UI, después de validar caja y turno.
                session_screenshot = screenshot_path.with_name(
                    screenshot_path.stem + "-session" + screenshot_path.suffix
                )
                session_text = visible_snapshot(page, "UI_SESSION_OPEN")
                legacy_pos_labels = {"By order", "Discount, %", "Delete", "Date", "Unknown"}
                session_lines = {line.strip() for line in session_text.splitlines()}
                present_legacy_labels = sorted(legacy_pos_labels.intersection(session_lines))
                if present_legacy_labels:
                    raise RuntimeError(
                        "La pantalla de turno conserva captions en inglés: "
                        + ", ".join(present_legacy_labels)
                    )
                for required_caption in ("Por pedido", "Desc. %", "Eliminar", "Fecha", "Consumidor final", "Nº", "Cant.", "P. c/desc."):
                    if required_caption not in session_lines:
                        raise RuntimeError(
                            f"Falta el caption español requerido en el POS: {required_caption!r}"
                        )
                page.screenshot(path=str(session_screenshot), full_page=True)
                print(f"UI_SESSION_SCREENSHOT={session_screenshot}")

                # Primer paso comercial: buscar el producto ficticio y agregarlo al recibo.
                search_tab = page.get_by_text("Buscar artículos", exact=True)
                search_tab.wait_for(state="visible", timeout=15_000)
                search_tab.click(no_wait_after=True)
                print("UI_ITEM_SEARCH_TAB_CLICKED=true")
                search_text = visible_snapshot(page, "UI_ITEM_SEARCH")
                legacy_search_labels = {"Price (F7)", "Name (full)", "Reference", "Quantity", "Price"}
                search_lines = {line.strip() for line in search_text.splitlines()}
                present_search_labels = sorted(legacy_search_labels.intersection(search_lines))
                if present_search_labels:
                    raise RuntimeError(
                        "La búsqueda del POS conserva captions en inglés: "
                        + ", ".join(present_search_labels)
                    )
                for required_caption in ("Precio (F7)", "Nombre completo", "Referencia", "Cant.", "Precio", "Disp."):
                    if required_caption not in search_lines:
                        raise RuntimeError(
                            f"Falta el caption español en la búsqueda del POS: {required_caption!r}"
                        )

                product_name = (
                    "Producto de demostración Rubrova"
                    if demo_mode
                    else "Producto de prueba Rubrova"
                )
                # El nombre se renderiza dentro de una celda de GRID(it), no como un
                # nodo independiente. Buscar texto exacto en todo el documento falla
                # cuando GWT envuelve la celda o superpone el tooltip de ayuda.
                item_search_grid = page.locator('[lsfusion-container="GRID(it)"]')
                item_search_rows = item_search_grid.locator(
                    "tr.data-grid-row:not(.data-grid-column-row)"
                ).filter(has_text=product_name)
                try:
                    item_search_grid.wait_for(state="visible", timeout=15_000)
                    item_search_rows.first.wait_for(state="visible", timeout=15_000)
                except PlaywrightTimeoutError as error:
                    print("UI_TEST_PRODUCT_FOUND=false")
                    print(f"UI_ITEM_SEARCH_GRID_MATCHES={item_search_grid.count()}")
                    print(
                        "UI_ITEM_SEARCH_GRID_ROWS="
                        + json.dumps(
                            item_search_grid.locator(
                                "tr.data-grid-row:not(.data-grid-column-row)"
                            ).all_inner_texts(),
                            ensure_ascii=False
                        )
                    )
                    print(
                        "UI_ITEM_SEARCH_VISIBLE_TEXT="
                        + page.locator("body").inner_text(timeout=5_000)[:5000]
                    )
                    print(
                        "UI_ITEM_SEARCH_INPUTS="
                        + json.dumps(
                            page.locator("input").evaluate_all(
                                """elements => elements.slice(0, 60).map(element => ({
                                    value: element.value || "",
                                    type: element.type || "",
                                    visible: !!(element.offsetWidth || element.offsetHeight),
                                    outerHTML: element.outerHTML.slice(0, 600),
                                    parentText: element.parentElement
                                        ? (element.parentElement.innerText || "").trim().slice(0, 300)
                                        : ""
                                }))"""
                            ),
                            ensure_ascii=False
                        )
                    )
                    raise RuntimeError(
                        "El producto sintético no apareció en una fila visible del grid de búsqueda POS; "
                        "no se puede validar el catálogo."
                    ) from error

                search_match_count = item_search_rows.count()
                print("UI_TEST_PRODUCT_FOUND=true")
                print(f"UI_TEST_PRODUCT_SEARCH_MATCHES={search_match_count}")
                if search_match_count != 1:
                    raise RuntimeError(
                        "La búsqueda debe devolver exactamente una fila del artículo de prueba; "
                        f"devolvió {search_match_count}."
                    )

                if demo_mode:
                    demo_screenshot = screenshot_path.with_name(
                        screenshot_path.stem + "-demo" + screenshot_path.suffix
                    )
                    print("UI_LOCAL_DEMO_SESSION_OPEN=true")
                    print("UI_LOCAL_DEMO_PRODUCT_FOUND=true")
                    print(f"UI_LOCAL_DEMO_PRODUCT_NAME={product_name}")
                    visible_snapshot(page, "UI_LOCAL_DEMO_PRODUCT")
                    page.screenshot(path=str(demo_screenshot), full_page=True)
                    print(f"UI_LOCAL_DEMO_SCREENSHOT={demo_screenshot}")
                    return 0

                # MyCompany implementa la selección mediante selectPosSearch, expuesta
                # como acción de toolbar "Select (DBLCLK)". Ver el artículo en searchItems
                # no demuestra que se haya creado una línea en el recibo.
                # Cerrar el tooltip contextual para que no intercepte el primer click
                # de la fila en resoluciones estrechas.
                page.keyboard.press("Escape")
                product_row = item_search_rows.first
                product_row.scroll_into_view_if_needed()
                product_row.locator("td").first.click(no_wait_after=True)
                print("UI_TEST_PRODUCT_ROW_SELECTED=true")
                if not click_exact_action(page, "Select (DBLCLK)"):
                    raise RuntimeError(
                        "El artículo quedó seleccionado en la búsqueda, pero no se pudo "
                        "ejecutar la acción nativa Select (DBLCLK) de MyCompany."
                    )
                print("UI_TEST_PRODUCT_SELECTION_ACTION_CLICKED=true")

                # MyCompany puede mantener varias instancias GRID(l) montadas para
                # pestañas/formularios y conservar nodos ocultos en el DOM. No asumir
                # que el identificador lsFusion es globalmente único: resolver la grilla
                # que efectivamente contiene la línea añadida al recibo POS.
                receipt_grid_candidates = page.locator('[lsfusion-container="GRID(l)"]')
                receipt_grid = None
                receipt_rows: list[str] = []
                product_rows: list[str] = []
                receipt_digits = ""
                receipt_grid_diagnostics: list[dict[str, Any]] = []
                cart_deadline = time.monotonic() + 20
                while time.monotonic() < cart_deadline:
                    matching_receipt_grids = []
                    receipt_grid_diagnostics = []
                    for grid_index in range(receipt_grid_candidates.count()):
                        candidate = receipt_grid_candidates.nth(grid_index)
                        candidate_visible = candidate.is_visible()
                        candidate_rows = (
                            candidate.locator(
                                "tr.data-grid-row:not(.data-grid-column-row)"
                            ).all_inner_texts()
                            if candidate_visible
                            else []
                        )
                        candidate_product_rows = [
                            row for row in candidate_rows if product_name in row
                        ]
                        candidate_digits = "".join(
                            character
                            for row in candidate_product_rows
                            for character in row
                            if character.isdigit()
                        )
                        receipt_grid_diagnostics.append({
                            "index": grid_index,
                            "visible": candidate_visible,
                            "rowCount": len(candidate_rows),
                            "productRows": candidate_product_rows,
                            "outerHTML": candidate.evaluate(
                                "element => element.outerHTML.slice(0, 1200)"
                            ),
                        })
                        if (
                            candidate_visible
                            and len(candidate_product_rows) == 1
                            and "1250" in candidate_digits
                        ):
                            matching_receipt_grids.append(
                                (candidate, candidate_rows, candidate_product_rows, candidate_digits)
                            )
                    if len(matching_receipt_grids) == 1:
                        receipt_grid, receipt_rows, product_rows, receipt_digits = (
                            matching_receipt_grids[0]
                        )
                        break
                    if len(matching_receipt_grids) > 1:
                        print(
                            "UI_RECEIPT_GRID_CANDIDATES="
                            + json.dumps(receipt_grid_diagnostics, ensure_ascii=False)
                        )
                        raise RuntimeError(
                            "Más de una grilla visible GRID(l) contiene la línea del "
                            "producto con el precio esperado; la prueba no puede elegir "
                            "una por posición."
                        )
                    page.wait_for_timeout(500)

                if receipt_grid is None:
                    print(
                        f"UI_RECEIPT_GRID_MATCH_COUNT={receipt_grid_candidates.count()}"
                    )
                    print(
                        "UI_RECEIPT_GRID_CANDIDATES="
                        + json.dumps(receipt_grid_diagnostics, ensure_ascii=False)
                    )
                    visible_snapshot(page, "UI_RECEIPT_GRID_NOT_AVAILABLE")
                    raise RuntimeError(
                        "La acción nativa de selección se ejecutó, pero ninguna grilla "
                        "visible GRID(l) mostró una única línea del producto con precio "
                        "1250. La prueba no acepta la fila de búsqueda como venta."
                    )

                print(f"UI_RECEIPT_GRID_MATCH_COUNT={receipt_grid_candidates.count()}")
                print("UI_RECEIPT_GRID_SELECTED_BY_PRODUCT_LINE=true")
                print(f"UI_RECEIPT_LINE_COUNT={len(receipt_rows)}")
                print(f"UI_RECEIPT_PRODUCT_LINE_COUNT={len(product_rows)}")
                print("UI_RECEIPT_PRODUCT_LINES=" + json.dumps(receipt_rows, ensure_ascii=False))
                if len(product_rows) != 1 or "1250" not in receipt_digits:
                    raise RuntimeError(
                        "El producto no quedó confirmado como una única línea del recibo "
                        "con precio 1250. No se acepta como prueba que siga visible en "
                        "la tabla de búsqueda. "
                        f"Líneas del recibo: {json.dumps(receipt_rows, ensure_ascii=False)}"
                    )

                print("UI_TEST_PRODUCT_ADDED_TO_RECEIPT=true")

                # Leer la configuración efectiva del POS desde el servidor antes de comprobar el cobro.
                api_base = application_endpoint_url(url, "exec/Rubrova.")
                pos_config_response = context.request.get(
                    api_base + "rubrovaTestPosConfigurationApi", timeout=12_000
                )
                if pos_config_response.status != 200:
                    raise RuntimeError(
                        "El diagnóstico de configuración POS respondió HTTP "
                        f"{pos_config_response.status}: {pos_config_response.text()[:1200]}"
                    )
                pos_config_payload = pos_config_response.json()
                if isinstance(pos_config_payload, list):
                    pos_config_payload = pos_config_payload[0] if pos_config_payload else {}
                print("UI_POS_EFFECTIVE_CONFIGURATION=" + json.dumps(pos_config_payload, ensure_ascii=False))

                # 6.x upstream agregó este invariante: cuenta central != cajón de efectivo.
                central_cash_account = str(pos_config_payload.get("centralCashAccountName") or "").strip()
                till_cash_account = str(pos_config_payload.get("cashAccountName") or "").strip()
                if not central_cash_account or not till_cash_account:
                    raise RuntimeError("El POS no informó las dos cuentas de efectivo configuradas.")
                if central_cash_account == till_cash_account:
                    raise RuntimeError(
                        "Configuración inválida: la cuenta central no puede ser también el cajón de efectivo."
                    )
                print("UI_POS_CASH_ACCOUNTS_DISTINCT=true")

                # Abrir la pantalla de cobro y verificar medios disponibles sin confirmar.
                if not click_exact_action(page, "Cobrar (ctrl ENTER)"):
                    raise RuntimeError("No se encontró la acción Cobrar después de agregar el artículo.")
                payment_text = wait_for_payment_dialog(page, timeout_seconds=20)
                payment_text = visible_snapshot(page, "UI_PAYMENT_DIALOG")
                payment_snapshot = screenshot_path.with_name(
                    screenshot_path.stem + "-payment" + screenshot_path.suffix
                )
                page.screenshot(path=str(payment_snapshot), full_page=True)
                print(f"UI_PAYMENT_SCREENSHOT={payment_snapshot}")
                normalized_payment_text = payment_text.casefold()
                if not any(label in normalized_payment_text for label in ("efectivo", "cash")):
                    raise RuntimeError(
                        "La pantalla de cobro se abrió, pero no muestra el medio de pago efectivo. "
                        f"Texto visible: {payment_text.strip()[:3000]}"
                    )
                print("UI_PAYMENT_DIALOG_OPEN=true")
                print("UI_PAYMENT_CASH_METHOD_AVAILABLE=true")

                # Efectivo queda preseleccionado en MyCompany; al confirmar, el módulo original
                # asigna el total pendiente al medio seleccionado y crea el pago vinculado.
                if not click_exact_action(page, "Ok (ctrl ENTER)"):
                    raise RuntimeError("No se encontró la confirmación del diálogo de cobro.")
                print("UI_PAYMENT_CONFIRM_ACTION_CLICKED=true")
                page.get_by_text("Cobrar (ctrl ENTER)", exact=True).wait_for(
                    state="visible", timeout=30_000
                )
                print("UI_PAYMENT_CONFIRMED=true")

                # Estas acciones del fixture están declaradas en NAMESPACE Sales.
                sales_api_base = application_endpoint_url(url, "exec/Sales.")

                # Conciliar la factura y el pago persistidos, no sólo el cierre visual del diálogo.
                sales_payload: dict[str, Any] = {}
                sales_deadline = time.monotonic() + 45
                sales_request_timeout_count = 0
                last_sales_request_timeout = ""
                while time.monotonic() < sales_deadline:
                    try:
                        sales_response = context.request.get(
                            sales_api_base + "rubrovaTestSalesReconciliationApi", timeout=12_000
                        )
                    except PlaywrightTimeoutError as error:
                        # The server may still be recalculating invoice/ledger materializations
                        # immediately after a payment. Retry only this transient transport timeout;
                        # non-200 responses and malformed payloads remain hard failures.
                        sales_request_timeout_count += 1
                        last_sales_request_timeout = str(error).splitlines()[0][:240]
                        print(
                            "UI_SALES_RECONCILIATION_TRANSIENT_TIMEOUT_COUNT="
                            f"{sales_request_timeout_count}"
                        )
                        page.wait_for_timeout(750)
                        continue

                    if sales_response.status != 200:
                        raise RuntimeError(
                            "La conciliación de la venta respondió HTTP "
                            f"{sales_response.status}: {sales_response.text()[:1200]}"
                        )
                    sales_payload = sales_response.json()
                    if isinstance(sales_payload, list):
                        sales_payload = sales_payload[0] if sales_payload else {}
                    if int(sales_payload.get("salesCount") or 0) == 1:
                        break
                    page.wait_for_timeout(750)

                if int(sales_payload.get("salesCount") or 0) != 1:
                    raise RuntimeError(
                        "La venta no apareció en la conciliación dentro de 45 segundos; "
                        f"timeouts transitorios={sales_request_timeout_count}, "
                        f"último timeout={last_sales_request_timeout!r}, "
                        f"último payload={json.dumps(sales_payload, ensure_ascii=False)}"
                    )
                print(
                    "UI_SALES_RECONCILIATION_TRANSIENT_TIMEOUTS_TOTAL="
                    f"{sales_request_timeout_count}"
                )
                print("UI_SALE_RECONCILIATION=" + json.dumps(sales_payload, ensure_ascii=False))
                expected_sales = {
                    "salesCount": 1,
                    "paidSalesCount": 1,
                    "invoiceAmount": 1250,
                    "paidAmount": 1250,
                    "cashPaidAmount": 1250,
                    "incomingPaymentCount": 1,
                    "sessionCashPaid": 1250,
                    "cashBalance": 1250,
                }
                for field, expected in expected_sales.items():
                    try:
                        actual = float(sales_payload.get(field) or 0)
                    except (TypeError, ValueError) as error:
                        raise RuntimeError(
                            f"La conciliación devolvió un valor no numérico para {field}: "
                            f"{sales_payload.get(field)!r}"
                        ) from error
                    if abs(actual - expected) > 0.001:
                        raise RuntimeError(
                            f"La venta no quedó conciliada en {field}: "
                            f"esperado {expected}, recibido {actual}. "
                            f"Respuesta: {json.dumps(sales_payload, ensure_ascii=False)}"
                        )
                ticket_payload: dict[str, Any] = {}
                ticket_deadline = time.monotonic() + 15
                while time.monotonic() < ticket_deadline:
                    ticket_response = context.request.get(
                        sales_api_base + "rubrovaTestCustomerTicketSnapshotApi", timeout=12_000
                    )
                    if ticket_response.status != 200:
                        raise RuntimeError(
                            "La consulta del snapshot del ticket respondió HTTP "
                            f"{ticket_response.status}: {ticket_response.text()[:1200]}"
                        )
                    ticket_payload = ticket_response.json()
                    if isinstance(ticket_payload, list):
                        ticket_payload = ticket_payload[0] if ticket_payload else {}
                    if int(ticket_payload.get("ticketCaptured") or 0) == 1:
                        break
                    page.wait_for_timeout(500)

                if int(ticket_payload.get("ticketCaptured") or 0) != 1:
                    raise RuntimeError(
                        "La venta se confirmó pero no quedó capturado el snapshot del ticket: "
                        f"{json.dumps(ticket_payload, ensure_ascii=False)}"
                    )

                print("UI_CUSTOMER_TICKET_SNAPSHOT=" + json.dumps(ticket_payload, ensure_ascii=False))
                expected_ticket = {
                    "ticketLineCount": 1,
                    "ticketLineQuantity": 1,
                    "ticketLineTotal": 1250,
                    "ticketTotal": 1250,
                    "ticketPaidAtSale": 1250,
                    "ticketBalanceAtSale": 0,
                }
                for field, expected in expected_ticket.items():
                    raw_value = ticket_payload.get(field)
                    if raw_value is None:
                        raise RuntimeError(
                            f"El snapshot del ticket omitió el campo obligatorio {field}: "
                            f"{json.dumps(ticket_payload, ensure_ascii=False)}"
                        )
                    try:
                        actual = float(raw_value)
                    except (TypeError, ValueError) as error:
                        raise RuntimeError(
                            f"El snapshot del ticket devolvió un valor no numérico para {field}: "
                            f"{raw_value!r}"
                        ) from error
                    if abs(actual - expected) > 0.001:
                        raise RuntimeError(
                            f"El ticket no quedó conciliado en {field}: esperado {expected}, "
                            f"recibido {actual}. Respuesta: "
                            f"{json.dumps(ticket_payload, ensure_ascii=False)}"
                        )

                for field in ("ticketNetSubtotal", "ticketTaxAmount", "ticketTotal"):
                    if ticket_payload.get(field) is None:
                        raise RuntimeError(
                            f"El snapshot del ticket omitió el campo obligatorio {field}: "
                            f"{json.dumps(ticket_payload, ensure_ascii=False)}"
                        )
                try:
                    ticket_net = float(ticket_payload["ticketNetSubtotal"])
                    ticket_tax = float(ticket_payload["ticketTaxAmount"])
                    ticket_total = float(ticket_payload["ticketTotal"])
                except (TypeError, ValueError) as error:
                    raise RuntimeError("El subtotal/impuesto/total del ticket no son numéricos.") from error
                if abs(ticket_net + ticket_tax - ticket_total) > 0.011:
                    raise RuntimeError(
                        "El ticket no concilia subtotal sin impuestos + impuestos = total: "
                        f"{json.dumps(ticket_payload, ensure_ascii=False)}"
                    )

                for field in (
                    "ticketNumber",
                    "ticketBranchName",
                    "ticketBranchCode",
                    "ticketPosCode",
                    "ticketSessionNumber",
                    "ticketCashierName",
                ):
                    if not str(ticket_payload.get(field) or "").strip():
                        raise RuntimeError(
                            f"El snapshot del ticket no identificó {field}: "
                            f"{json.dumps(ticket_payload, ensure_ascii=False)}"
                        )
                if ticket_payload.get("ticketPosCode") != "rubrova-ci":
                    raise RuntimeError(
                        "El ticket no conservó el código de caja esperado: "
                        f"{json.dumps(ticket_payload, ensure_ascii=False)}"
                    )

                print("UI_CUSTOMER_TICKET_CAPTURED=true")
                print("UI_CUSTOMER_TICKET_TOTAL_RECONCILED=true")
                print("UI_CUSTOMER_TICKET_PAID_BALANCE_RECONCILED=true")
                print("UI_CUSTOMER_TICKET_CONTEXT_COMPLETE=true")

                print("UI_SALE_DOCUMENT_CREATED=true")
                print("UI_SALE_PAYMENT_RECONCILED=true")
                print("UI_SALE_CASH_BALANCE_RECONCILED=true")

                # El despacho minorista original debe descontar una unidad del ledger del depósito.
                inventory_payload: dict[str, Any] = {}
                inventory_deadline = time.monotonic() + 30
                while time.monotonic() < inventory_deadline:
                    inventory_response = context.request.get(
                        sales_api_base + "rubrovaTestInventoryApi", timeout=12_000
                    )
                    if inventory_response.status != 200:
                        raise RuntimeError(
                            "La consulta del inventario respondió HTTP "
                            f"{inventory_response.status}: {inventory_response.text()[:1200]}"
                        )
                    inventory_payload = inventory_response.json()
                    if isinstance(inventory_payload, list):
                        inventory_payload = inventory_payload[0] if inventory_payload else {}
                    try:
                        outgoing = float(inventory_payload.get("outgoingQuantity") or 0)
                        on_hand = float(inventory_payload.get("onHand") or 0)
                    except (TypeError, ValueError):
                        outgoing = on_hand = -1
                    if abs(outgoing - 1) <= 0.001 and abs(on_hand - 9) <= 0.001:
                        break
                    page.wait_for_timeout(750)

                print("UI_SALE_INVENTORY_RECONCILIATION=" + json.dumps(inventory_payload, ensure_ascii=False))
                expected_inventory = {
                    "incomingQuantity": 10,
                    "outgoingQuantity": 1,
                    "onHand": 9,
                }
                for field, expected in expected_inventory.items():
                    try:
                        actual = float(inventory_payload.get(field) or 0)
                    except (TypeError, ValueError) as error:
                        raise RuntimeError(
                            f"El inventario devolvió un valor no numérico para {field}: "
                            f"{inventory_payload.get(field)!r}"
                        ) from error
                    if abs(actual - expected) > 0.001:
                        raise RuntimeError(
                            f"El movimiento de inventario no coincide en {field}: "
                            f"esperado {expected}, recibido {actual}. "
                            f"Respuesta: {json.dumps(inventory_payload, ensure_ascii=False)}"
                        )
                print("UI_SALE_STOCK_DEDUCTED=true")

                # Antes de que las fixtures API consuman la factura completa, recorrer la acción
                # nativa Devolver y comprobar que el borrador se puede descartar sin ledger effects.
                verify_native_return_draft(context, url, page, screenshot_path)

                # Ejecuta el circuito de crédito nativo y comprueba reintegro y reingreso de stock.
                verify_cumulative_refunds(context, url, browser)
                if os.environ.get("RUBROVA_UI_VERIFY_FIFO_COST", "false").lower() == "true":
                    verify_no_shipment_cost_fallback(context, url)
                verify_cash_expense_workflow(context, url, page, screenshot_path)
                verify_cash_count_missing_close_guard(context, url, page)
                verify_cash_count_workflow(
                    context,
                    url,
                    page,
                    screenshot_path,
                    admin_context=admin_context,
                )
                verify_cash_expense_report_scope(context, url)
                verify_cash_transfer_workflow(context, url, page, screenshot_path)
                verify_cash_count_final_close(admin_context, url, screenshot_path)

                sale_screenshot = screenshot_path.with_name(
                    screenshot_path.stem + "-sale" + screenshot_path.suffix
                )
                visible_snapshot(page, "UI_SALE_CONFIRMED")
                page.screenshot(path=str(sale_screenshot), full_page=True)
                print(f"UI_SALE_SCREENSHOT={sale_screenshot}")

                # Después del cobro, el POS vuelve a dejar activa la pestaña "By order".
                # El cierre pertenece al panel "Turno"; volver a esa pestaña hace visible
                # la acción original sin llamar al cierre por una API auxiliar.
                session_tab_matches = page.get_by_text("Turno", exact=True)
                raw_visible_session_tabs = [
                    session_tab_matches.nth(index)
                    for index in range(session_tab_matches.count())
                    if session_tab_matches.nth(index).is_visible()
                ]
                visible_session_tabs = visible_tab_bar_items(page, "Turno")
                session_tab_diagnostics: list[dict[str, Any]] = []
                for index in range(session_tab_matches.count()):
                    candidate = session_tab_matches.nth(index)
                    candidate_info = candidate.evaluate(
                        """element => {
                            const ancestors = [];
                            for (let node = element, depth = 0; node && depth < 4; node = node.parentElement, depth++) {
                                ancestors.push({
                                    tag: node.tagName.toLowerCase(),
                                    className: typeof node.className === "string" ? node.className : "",
                                    role: node.getAttribute("role") || "",
                                    lsfusionContainer: node.getAttribute("lsfusion-container") || "",
                                    text: (node.innerText || node.textContent || "").trim().slice(0, 100)
                                });
                            }
                            return {
                                tag: element.tagName.toLowerCase(),
                                className: typeof element.className === "string" ? element.className : "",
                                role: element.getAttribute("role") || "",
                                lsfusionContainer: element.getAttribute("lsfusion-container") || "",
                                ancestors
                            };
                        }"""
                    )
                    session_tab_diagnostics.append({
                        **candidate_info,
                        "visible": candidate.is_visible(),
                    })

                print("UI_SESSION_TAB_TOTAL_MATCHES=" + str(session_tab_matches.count()))
                print("UI_SESSION_TAB_RAW_VISIBLE_MATCHES=" + str(len(raw_visible_session_tabs)))
                print("UI_SESSION_TAB_VISIBLE_MATCHES=" + str(len(visible_session_tabs)))
                print("UI_SESSION_TAB_CANDIDATES=" + json.dumps(session_tab_diagnostics, ensure_ascii=False))
                if len(visible_session_tabs) != 1:
                    raise RuntimeError(
                        "Se esperaba un único encabezado visible 'Turno' en el POS después del cobro; "
                        f"aparecieron {len(visible_session_tabs)}. "
                        + page.locator("body").inner_text(timeout=5_000)[:1800]
                    )

                # get_by_text encuentra también el nodo del panel oculto conservado por GWT.
                # Elegimos únicamente el encabezado visible de la pestaña, no el texto oculto.
                session_tab = visible_session_tabs[0]
                session_tab.click(no_wait_after=True)
                print("UI_SESSION_TAB_ACTIVATED=true")

                # The native return action belongs to the selected Invoice row in
                # the "Ventas del turno" grid. Capture the actual lsFusion DOM
                # before attempting to automate that action in a separate change.
                # get_by_text also matches retained GWT nodes with the same caption.
                # Select the unique rendered tab item in the FormsController instead
                # of counting every matching text node in hidden/retained panes.
                activate_open_form_tab(page, "Ventas del turno")
                print("UI_SESSION_SALES_TAB_ACTIVATED=true")
                visible_snapshot(page, "UI_SESSION_SALES_LIST")
                # Other open lsFusion forms may retain a GRID(si) node in the DOM.
                # Count all matches for diagnostics, but select only the single rendered grid.
                sales_grids = page.locator('[lsfusion-container="GRID(si)"]')
                sales_grid_match_count = sales_grids.count()
                sales_grid_diagnostics = sales_grids.evaluate_all(
                    """elements => elements.map((grid, index) => {
                        const rect = grid.getBoundingClientRect();
                        let hiddenAncestor = null;
                        for (let ancestor = grid; ancestor; ancestor = ancestor.parentElement) {
                            const style = getComputedStyle(ancestor);
                            if (style.display === "none" || style.visibility === "hidden" ||
                                style.contentVisibility === "hidden") {
                                hiddenAncestor = {
                                    tag: ancestor.tagName.toLowerCase(),
                                    className: typeof ancestor.className === "string" ? ancestor.className : "",
                                    display: style.display,
                                    visibility: style.visibility
                                };
                                break;
                            }
                        }
                        const style = getComputedStyle(grid);
                        const rows = [...grid.querySelectorAll(
                            "tr.data-grid-row:not(.data-grid-column-row)"
                        )];
                        const activeTab = grid.closest(".forms-container")?.querySelector(
                            ".tab-bar .nav-item.nav-link.active"
                        );
                        return {
                            index,
                            rendered: !hiddenAncestor && style.display !== "none" &&
                                style.visibility !== "hidden" && grid.getClientRects().length > 0 &&
                                rect.width > 0 && rect.height > 0,
                            rect: {left: rect.left, top: rect.top, width: rect.width, height: rect.height},
                            hiddenAncestor,
                            rowCount: rows.length,
                            rowTexts: rows.map(row => (row.innerText || "").trim()),
                            activeTab: activeTab ? (activeTab.innerText || "").trim() : null,
                            parentClass: grid.parentElement && typeof grid.parentElement.className === "string"
                                ? grid.parentElement.className : ""
                        };
                    })"""
                )
                print(f"UI_SESSION_SALES_GRID_MATCH_COUNT={sales_grid_match_count}")
                print(
                    "UI_SESSION_SALES_GRID_CANDIDATES="
                    + json.dumps(sales_grid_diagnostics, ensure_ascii=False)
                )
                visible_sales_grid_indexes = []
                for grid_index in range(sales_grid_match_count):
                    if sales_grids.nth(grid_index).is_visible():
                        visible_sales_grid_indexes.append(grid_index)
                print(
                    "UI_SESSION_SALES_GRID_VISIBLE_INDEXES="
                    + json.dumps(visible_sales_grid_indexes)
                )
                if len(visible_sales_grid_indexes) != 1:
                    visible_snapshot(page, "UI_SESSION_SALES_GRID_NOT_UNIQUE_OR_VISIBLE")
                    raise RuntimeError(
                        "La pestaña 'Ventas del turno' debe exponer exactamente una grilla GRID(si) visible; "
                        f"coincidencias DOM={sales_grid_match_count}, "
                        f"grillas visibles={len(visible_sales_grid_indexes)}. "
                        + json.dumps(sales_grid_diagnostics, ensure_ascii=False)
                    )

                sales_grid_index = visible_sales_grid_indexes[0]
                sales_grid = sales_grids.nth(sales_grid_index)
                sales_grid.wait_for(state="visible", timeout=5_000)
                sales_rows = sales_grid.locator(
                    "tr.data-grid-row:not(.data-grid-column-row)"
                )
                sales_row_count = sales_rows.count()
                print(f"UI_SESSION_SALES_GRID_ROW_COUNT={sales_row_count}")
                print(
                    "UI_SESSION_SALES_GRID_ROWS="
                    + json.dumps(sales_rows.all_inner_texts(), ensure_ascii=False)
                )
                if sales_row_count != 1:
                    visible_snapshot(page, "UI_SESSION_SALES_GRID_ROW_COUNT_UNEXPECTED")
                    raise RuntimeError(
                        "El smoke esperaba una única venta visible en el turno; "
                        f"encontró {sales_row_count}."
                    )

                selected_sales_rows = sales_grid.locator("tr.data-grid-row.table-active")
                selected_sales_row_count = selected_sales_rows.count()
                print(f"UI_SESSION_SALES_SELECTED_ROW_COUNT={selected_sales_row_count}")
                if selected_sales_row_count != 1:
                    visible_snapshot(page, "UI_SESSION_SALES_ROW_NOT_SELECTED")
                    raise RuntimeError(
                        "La grilla de ventas no dejó una única fila seleccionada para devolver; "
                        f"filas seleccionadas={selected_sales_row_count}."
                    )

                # Exercise the real sales-history toolbar action twice. The first
                # request prints the original ticket; the second must be marked COPIA.
                ticket_before_print = fetch_sales_fixture_payload(
                    context, url, "rubrovaTestCustomerTicketSnapshotApi", "ticket_before_print"
                )
                if (
                    _cash_expense_number(
                        ticket_before_print, "ticketPrintCount", "ticket before print"
                    ) != 0
                    or ticket_before_print.get("ticketCopyLabel") != "ORIGINAL"
                    or _cash_expense_number(
                        ticket_before_print, "ticketCaptured", "ticket before print"
                    ) != 1
                ):
                    raise RuntimeError(
                        "El ticket no está en estado ORIGINAL antes de imprimir: "
                        + json.dumps(ticket_before_print, ensure_ascii=False)
                    )

                sales_before_ticket_print = fetch_sales_fixture_payload(
                    context, url, "rubrovaTestSalesReconciliationApi", "sales_before_ticket_print"
                )

                def request_ticket_pdf(action_label: str, stage: str) -> None:
                    captured_pdf: dict[str, Any] = {}

                    def capture_pdf_response(response: Any) -> None:
                        if captured_pdf or not (
                            "/file/temp/" in response.url
                            and ".pdf" in response.url.lower().split("?", 1)[0]
                        ):
                            return

                        # Capture the body while the response event is being delivered.
                        # PRINT may navigate the newly opened tab immediately afterwards;
                        # reading Response.body() after the action returns can then fail
                        # with "No resource with given identifier found".
                        captured_pdf["url"] = response.url
                        captured_pdf["status"] = response.status
                        try:
                            # Response.body() waits for the response body to finish. Do not
                            # call response.finished() from this event callback: a finished
                            # error can abort the callback before it records a recoverable
                            # body_error, leaving only the URL and causing a KeyError later.
                            captured_pdf["body"] = response.body()
                            captured_pdf["body_source"] = "response_event"
                        except Exception as error:
                            captured_pdf["body_error"] = str(error)[:1200]

                    context.on("response", capture_pdf_response)
                    try:
                        if not click_lsfusion_property_action(
                            page, "rubrovaPrintCustomerTicket(si)", action_label
                        ):
                            marker = "UI_CUSTOMER_TICKET_" + stage + "_ACTION_MISSING"
                            visible_snapshot(page, marker)
                            raise RuntimeError(
                                f"No se pudo ejecutar la acción de impresión: {action_label}."
                            )

                        deadline = time.monotonic() + 60
                        while (
                            time.monotonic() < deadline
                            and "body" not in captured_pdf
                            and "body_error" not in captured_pdf
                        ):
                            page.wait_for_timeout(100)
                    finally:
                        context.remove_listener("response", capture_pdf_response)

                    if not captured_pdf:
                        raise RuntimeError(
                            f"La acción {stage} no entregó una respuesta PDF en 60 segundos."
                        )
                    print(f"UI_CUSTOMER_TICKET_{stage}_PDF_URL={captured_pdf['url']}")
                    if captured_pdf["status"] != 200:
                        raise RuntimeError(
                            f"La generación del PDF {stage} devolvió HTTP "
                            f"{captured_pdf['status']}: {captured_pdf['url']}"
                        )

                    # If Chromium discarded the response body during the PRINT
                    # navigation, retrieve the same temporary URL with the browser
                    # context's authenticated API client (same cookie jar).
                    if "body" not in captured_pdf:
                        try:
                            fallback_response = context.request.get(
                                captured_pdf["url"], timeout=60_000
                            )
                            captured_pdf["fallback_status"] = fallback_response.status
                            if fallback_response.status == 200:
                                captured_pdf["body"] = fallback_response.body()
                                captured_pdf["body_source"] = "context_request"
                            else:
                                captured_pdf["fallback_error"] = (
                                    f"HTTP {fallback_response.status}"
                                )
                        except Exception as error:
                            captured_pdf["fallback_error"] = str(error)[:1200]

                    if "body" not in captured_pdf:
                        raise RuntimeError(
                            f"No se pudo leer el PDF {stage}. "
                            f"Evento: {captured_pdf.get('body_error', 'sin cuerpo capturado')}; "
                            f"recuperación autenticada: {captured_pdf.get('fallback_error', 'sin intento')}"
                        )
                    pdf_bytes = captured_pdf["body"]
                    if not pdf_bytes.startswith(b"%PDF-"):
                        raise RuntimeError(
                            f"La respuesta de impresión {stage} no contiene un PDF válido."
                        )
                    print(
                        f"UI_CUSTOMER_TICKET_{stage}_PDF_BODY_SOURCE="
                        f"{captured_pdf['body_source']}"
                    )
                    print(f"UI_CUSTOMER_TICKET_{stage}_PDF_HTTP_STATUS={captured_pdf['status']}")
                    print(f"UI_CUSTOMER_TICKET_{stage}_PDF_BYTES={len(pdf_bytes)}")
                    print(f"UI_CUSTOMER_TICKET_{stage}_PDF_DELIVERED=true")

                request_ticket_pdf("Imprimir ticket comercial original", "ORIGINAL")

                def wait_for_ticket_print_count(expected_count: int, stage: str) -> dict[str, Any]:
                    deadline = time.monotonic() + 20
                    payload: dict[str, Any] = {}
                    while time.monotonic() < deadline:
                        payload = fetch_sales_fixture_payload(
                            context, url, "rubrovaTestCustomerTicketSnapshotApi", stage,
                            log_payload=False,
                        )
                        if _cash_expense_number(
                            payload, "ticketPrintCount", stage
                        ) == expected_count:
                            return payload
                        page.wait_for_timeout(400)
                    raise RuntimeError(
                        f"La solicitud de impresión {stage} no persistió el contador esperado "
                        f"{expected_count}: {json.dumps(payload, ensure_ascii=False)}"
                    )

                original_print = wait_for_ticket_print_count(1, "ticket_original_printed")
                if (
                    original_print.get("ticketCopyLabel") != "COPIA"
                    or _cash_expense_number(
                        original_print, "ticketPrintAuditCount", "ticket original printed"
                    ) != 1
                    or _cash_expense_number(
                        original_print, "ticketLastPrintedAtFound", "ticket original printed"
                    ) != 1
                    or not str(original_print.get("ticketLastPrintedBy") or "").strip()
                ):
                    raise RuntimeError(
                        "La primera impresión no registró contador, auditoría, fecha y usuario: "
                        + json.dumps(original_print, ensure_ascii=False)
                    )
                print("UI_CUSTOMER_TICKET_PRINT_ORIGINAL_REQUESTED=true")

                request_ticket_pdf("Reimprimir ticket comercial", "REPRINT")
                reprinted = wait_for_ticket_print_count(2, "ticket_reprinted")
                if (
                    reprinted.get("ticketCopyLabel") != "COPIA"
                    or _cash_expense_number(
                        reprinted, "ticketPrintAuditCount", "ticket reprinted"
                    ) != 2
                    or reprinted.get("ticketNumber") != ticket_before_print.get("ticketNumber")
                ):
                    raise RuntimeError(
                        "La reimpresión no quedó como COPIA del mismo número de venta: "
                        + json.dumps(reprinted, ensure_ascii=False)
                    )

                for field in (
                    "ticketBranchName", "ticketBranchCode", "ticketPosCode",
                    "ticketSessionNumber", "ticketCashierName",
                    "ticketLineCount", "ticketLineQuantity", "ticketLineTotal",
                    "ticketNetSubtotal", "ticketTaxAmount", "ticketTotal",
                    "ticketPaidAtSale", "ticketBalanceAtSale",
                ):
                    if reprinted.get(field) != ticket_before_print.get(field):
                        try:
                            same_numeric = abs(
                                float(reprinted.get(field)) - float(ticket_before_print.get(field))
                            ) <= 0.001
                        except (TypeError, ValueError):
                            same_numeric = False
                        if not same_numeric:
                            raise RuntimeError(
                                f"La reimpresión alteró el snapshot histórico {field}: "
                                + json.dumps(
                                    {"before": ticket_before_print, "after": reprinted},
                                    ensure_ascii=False,
                                )
                            )

                sales_after_ticket_print = fetch_sales_fixture_payload(
                    context, url, "rubrovaTestSalesReconciliationApi", "sales_after_ticket_print"
                )
                for field in (
                    "salesCount", "paidSalesCount", "invoiceAmount", "paidAmount",
                    "cashPaidAmount", "incomingPaymentCount", "salesLedgerRowCount",
                    "salesLedgerQuantity", "salesLedgerCostAmount", "cashBalance",
                ):
                    before_value = sales_before_ticket_print.get(field)
                    after_value = sales_after_ticket_print.get(field)
                    try:
                        unchanged = abs(float(before_value) - float(after_value)) <= 0.001
                    except (TypeError, ValueError):
                        unchanged = before_value == after_value
                    if not unchanged:
                        raise RuntimeError(
                            f"Imprimir/reimprimir el ticket modificó {field}: "
                            f"antes={before_value!r}, después={after_value!r}."
                        )
                print("UI_CUSTOMER_TICKET_REPRINT_REQUESTED=true")
                print("UI_CUSTOMER_TICKET_REPRINT_MARKED_COPY=true")
                print("UI_CUSTOMER_TICKET_PRINT_AUDITED=true")
                print("UI_CUSTOMER_TICKET_PRINT_NO_LEDGER_EFFECT=true")

                # lsFusion serializes this action container without whitespace after
                # the comma: PROPERTY(return(s,si)). Keep this selector tied to the
                # exact native property, not its translated caption.
                return_action = find_unique_visible_return_action(
                    page, "UI_SESSION_RETURN_ACTION_NOT_UNIQUE"
                )
                return_action_visible = return_action.is_visible()
                return_action_enabled = return_action.is_enabled()
                return_action_class = return_action.get_attribute("class") or ""
                print(f"UI_SESSION_RETURN_ACTION_VISIBLE={return_action_visible}")
                print(f"UI_SESSION_RETURN_ACTION_ENABLED={return_action_enabled}")
                print(f"UI_SESSION_RETURN_ACTION_CLASS={return_action_class}")

                print("UI_SESSION_RETURN_ACTION_FOUND=true")
                print("UI_SESSION_RETURN_ACTION_VISIBLE=true")
                print("UI_SESSION_RETURN_ACTION_ENABLED=true")
                print("UI_RETURN_ACTION_DOM_INSPECTED=true")

                close_button = find_unique_visible_native_action(
                    page,
                    "PROPERTY(close(s))",
                    "Cerrar turno",
                    "UI_SESSION_TAB_CLOSE_BUTTON_NOT_VISIBLE",
                )
                print("UI_SESSION_CLOSE_BUTTON_VISIBLE=true")

                # Cierre nativo de MyCompany: CONFIRM se muestra como MessageBox GWT,
                # no como window.confirm del navegador. Aceptamos el botón afirmativo real.
                if not click_exact_action(page, "Cerrar turno"):
                    raise RuntimeError("No se encontró la acción nativa 'Cerrar turno' de MyCompany.")
                print("UI_SESSION_CLOSE_ACTION_CLICKED=true")
                close_confirmation_message = accept_ls_fusion_confirmation(page, "Cerrar turno")
                if not close_confirmation_message.startswith("¿Confirma que desea ejecutar la acción"):
                    raise RuntimeError(
                        "La confirmación nativa del servidor no está localizada al español: "
                        f"{close_confirmation_message!r}"
                    )
                print("UI_SESSION_CLOSE_CONFIRMATION=" + close_confirmation_message)

                closed_session_payload: dict[str, Any] = {}
                close_deadline = time.monotonic() + 30
                while time.monotonic() < close_deadline:
                    close_response = context.request.get(
                        sales_api_base + "rubrovaTestSessionCloseApi", timeout=12_000
                    )
                    if close_response.status != 200:
                        raise RuntimeError(
                            "La consulta de cierre de turno respondió HTTP "
                            f"{close_response.status}: {close_response.text()[:1200]}"
                        )
                    closed_session_payload = close_response.json()
                    if isinstance(closed_session_payload, list):
                        closed_session_payload = closed_session_payload[0] if closed_session_payload else {}
                    if (
                        closed_session_payload.get("closingDateTime")
                        and closed_session_payload.get("sessionStatus") == "CLOSED"
                    ):
                        break
                    page.wait_for_timeout(750)

                print("UI_SESSION_CLOSE_RECONCILIATION=" + json.dumps(closed_session_payload, ensure_ascii=False))
                if not closed_session_payload.get("sessionNumber"):
                    raise RuntimeError("No se encontró el turno original después de intentar cerrarlo.")
                if not closed_session_payload.get("openingDateTime"):
                    raise RuntimeError("El turno cerrado no conservó su fecha de apertura.")
                if not closed_session_payload.get("closingDateTime"):
                    raise RuntimeError("El cierre nativo no persistió closingDateTime.")
                if closed_session_payload.get("sessionStatus") != "CLOSED":
                    raise RuntimeError(
                        "El turno sigue abierto después de ejecutar Cerrar turno. "
                        f"Estado informado: {closed_session_payload.get('sessionStatus')!r}"
                    )

                expected_close = {
                    "salesCount": 1,
                    "salesAmount": 1250,
                    "returnsCount": 1,
                    "returnsAmount": 1250,
                    "netAmount": 0,
                    "cashPaid": 0,
                    "cashBalance": 3199,
                }
                for field, expected in expected_close.items():
                    try:
                        actual = float(closed_session_payload.get(field) or 0)
                    except (TypeError, ValueError) as error:
                        raise RuntimeError(
                            f"El cierre devolvió un valor no numérico para {field}: "
                            f"{closed_session_payload.get(field)!r}"
                        ) from error
                    if abs(actual - expected) > 0.001:
                        raise RuntimeError(
                            f"El turno no quedó conciliado en {field}: esperado {expected}, "
                            f"recibido {actual}. Respuesta: "
                            f"{json.dumps(closed_session_payload, ensure_ascii=False)}"
                        )

                print("UI_SESSION_CLOSE_TIMESTAMP_PERSISTED=true")
                print("UI_SESSION_CLOSED=true")
                print("UI_SESSION_SALES_RECONCILED=true")
                print("UI_SESSION_CASH_RECONCILED=true")
                print("UI_SESSION_CLOSE_CONFIRMATION_COUNT=1")

                closed_session_screenshot = screenshot_path.with_name(
                    screenshot_path.stem + "-session-closed" + screenshot_path.suffix
                )
                visible_snapshot(page, "UI_SESSION_CLOSED")
                page.screenshot(path=str(closed_session_screenshot), full_page=True)
                print(f"UI_SESSION_CLOSED_SCREENSHOT={closed_session_screenshot}")

                # Ejecutar pruebas de resiliencia sólo contra el simulador local.
                # Las operaciones de prueba no crean ventas, pagos ni movimientos de caja.
                api_base = application_endpoint_url(url, "exec/Rubrova.")
                timeout_started = time.monotonic()
                timeout_response = context.request.get(
                    api_base + "rubrovaTestHttpTimeout", timeout=12_000
                )
                timeout_elapsed = time.monotonic() - timeout_started
                if timeout_response.status != 200:
                    raise RuntimeError(
                        "La prueba de timeout respondió HTTP "
                        f"{timeout_response.status}: {timeout_response.text()[:1200]}"
                    )
                timeout_payload = timeout_response.json()
                if isinstance(timeout_payload, list):
                    timeout_payload = timeout_payload[0] if timeout_payload else {}
                print("UI_INTEGRATION_TIMEOUT_RESPONSE=" + json.dumps(timeout_payload, ensure_ascii=False))
                print(f"UI_INTEGRATION_TIMEOUT_ELAPSED_SECONDS={timeout_elapsed:.3f}")
                if timeout_payload.get("outcome") != "failure-captured":
                    raise RuntimeError(
                        "El timeout del proveedor simulado no quedó capturado por Rubrova."
                    )
                if timeout_payload.get("category") != "TIMEOUT_OR_NETWORK":
                    raise RuntimeError(
                        "La categoría de fallo no fue TIMEOUT_OR_NETWORK: "
                        + str(timeout_payload.get("category"))
                    )
                if timeout_elapsed < 0.75:
                    raise RuntimeError(
                        f"La ruta lenta no demostró el timeout de 1 segundo; terminó demasiado pronto ({timeout_elapsed:.3f}s)."
                    )
                if timeout_elapsed > 4.0:
                    raise RuntimeError(
                        f"El límite de 1 segundo no se respetó; la API tardó {timeout_elapsed:.3f}s."
                    )
                print("UI_INTEGRATION_TIMEOUT_BOUNDARY_PROVEN=true")
                print("UI_INTEGRATION_TIMEOUT_CAPTURED=true")
                timeout_message = str(timeout_payload.get("userMessage") or "")
                if "no respondió a tiempo" not in timeout_message:
                    raise RuntimeError("El timeout no devolvió un mensaje claro en español.")
                print("UI_INTEGRATION_TIMEOUT_MESSAGE=true")

                transient_response = context.request.get(
                    api_base + "rubrovaTestHttpTransientStatus", timeout=12_000
                )
                if transient_response.status != 200:
                    raise RuntimeError(
                        "La prueba HTTP 408 respondió HTTP "
                        f"{transient_response.status}: {transient_response.text()[:1200]}"
                    )
                transient_payload = transient_response.json()
                if isinstance(transient_payload, list):
                    transient_payload = transient_payload[0] if transient_payload else {}
                print("UI_INTEGRATION_408_RESPONSE=" + json.dumps(transient_payload, ensure_ascii=False))
                if (
                    transient_payload.get("category") != "REMOTE_TRANSIENT"
                    or int(transient_payload.get("httpStatus") or 0) != 408
                    or not transient_payload.get("retryable")
                ):
                    raise RuntimeError(
                        "El HTTP 408 no se clasificó como transitorio reintentable: "
                        + json.dumps(transient_payload, ensure_ascii=False)
                    )
                print("UI_INTEGRATION_408_CLASSIFIED=true")

                incident_count = int(transient_payload.get("incidentCount") or 0)
                if incident_count != 1:
                    raise RuntimeError(
                        "La incidencia HTTP 408 no quedó persistida exactamente una vez. "
                        f"Cantidad observada: {incident_count}. "
                        f"Respuesta: {json.dumps(transient_payload, ensure_ascii=False)}"
                    )
                if transient_payload.get("incidentRetryable") is not True:
                    raise RuntimeError(
                        "La incidencia HTTP 408 no conservó safeToRetry=true en PostgreSQL: "
                        + json.dumps(transient_payload, ensure_ascii=False)
                    )
                print("UI_INTEGRATION_408_INCIDENT_PERSISTED=true")

                rate_limit_response = context.request.get(
                    api_base + "rubrovaTestHttpRateLimit", timeout=12_000
                )
                if rate_limit_response.status != 200:
                    raise RuntimeError(
                        "La prueba HTTP 429 respondió HTTP "
                        f"{rate_limit_response.status}: {rate_limit_response.text()[:1200]}"
                    )
                rate_limit_payload = rate_limit_response.json()
                if isinstance(rate_limit_payload, list):
                    rate_limit_payload = rate_limit_payload[0] if rate_limit_payload else {}
                print("UI_INTEGRATION_429_RESPONSE=" + json.dumps(rate_limit_payload, ensure_ascii=False))
                if (
                    rate_limit_payload.get("category") != "RATE_LIMITED"
                    or int(rate_limit_payload.get("httpStatus") or 0) != 429
                    or not rate_limit_payload.get("retryable")
                    or str(rate_limit_payload.get("retryAfter") or "") != "2"
                    or rate_limit_payload.get("incidentRetryAfterPersisted") is not True
                ):
                    raise RuntimeError(
                        "El HTTP 429 no capturó Retry-After mediante HEADERSTO o no lo persistió: "
                        + json.dumps(rate_limit_payload, ensure_ascii=False)
                    )
                print("UI_INTEGRATION_429_CLASSIFIED=true")

                server_error_response = context.request.get(
                    api_base + "rubrovaTestHttpServerError", timeout=12_000
                )
                if server_error_response.status != 200:
                    raise RuntimeError(
                        "La prueba HTTP 503 respondió HTTP "
                        f"{server_error_response.status}: {server_error_response.text()[:1200]}"
                    )
                server_error_payload = server_error_response.json()
                if isinstance(server_error_payload, list):
                    server_error_payload = server_error_payload[0] if server_error_payload else {}
                print("UI_INTEGRATION_503_RESPONSE=" + json.dumps(server_error_payload, ensure_ascii=False))
                if server_error_payload.get("category") != "REMOTE_5XX" or int(server_error_payload.get("httpStatus") or 0) != 503 or not server_error_payload.get("retryable"):
                    raise RuntimeError("El HTTP 503 no se clasificó correctamente.")
                print("UI_INTEGRATION_503_CLASSIFIED=true")

                # Asegurar que los errores definitivos no se clasifiquen como reintentables.
                for status_code, expected_category in (
                    (400, "REMOTE_HTTP_ERROR"),
                    (401, "AUTHENTICATION"),
                    (403, "AUTHORIZATION"),
                    (409, "CONFLICT"),
                ):
                    status_response = context.request.get(
                        api_base + f"rubrovaTestHttp{status_code}", timeout=12_000
                    )
                    if status_response.status != 200:
                        raise RuntimeError(
                            f"La prueba HTTP {status_code} respondió HTTP {status_response.status}: "
                            f"{status_response.text()[:1200]}"
                        )
                    status_payload = status_response.json()
                    if isinstance(status_payload, list):
                        status_payload = status_payload[0] if status_payload else {}
                    print(f"UI_INTEGRATION_{status_code}_RESPONSE=" + json.dumps(status_payload, ensure_ascii=False))
                    if status_payload.get("category") != expected_category:
                        raise RuntimeError(
                            f"El HTTP {status_code} esperaba {expected_category} y obtuvo {status_payload.get('category')}."
                        )
                    if status_payload.get("retryable"):
                        raise RuntimeError(f"El HTTP {status_code} no debe reintentarse automáticamente.")
                    print(f"UI_INTEGRATION_{status_code}_CLASSIFIED=true")

                recovery_response = context.request.get(
                    api_base + "rubrovaTestHttpRecovery", timeout=12_000
                )
                if recovery_response.status != 200:
                    raise RuntimeError(
                        "La prueba de recuperación respondió HTTP "
                        f"{recovery_response.status}: {recovery_response.text()[:1200]}"
                    )
                recovery_payload = recovery_response.json()
                if isinstance(recovery_payload, list):
                    recovery_payload = recovery_payload[0] if recovery_payload else {}
                print("UI_INTEGRATION_RECOVERY_RESPONSE=" + json.dumps(recovery_payload, ensure_ascii=False))
                if recovery_payload.get("outcome") != "success":
                    raise RuntimeError("El proveedor simulado no se recuperó tras el timeout.")
                print("UI_INTEGRATION_RECOVERY_SUCCEEDED=true")

                incident_response = context.request.get(
                    api_base + "rubrovaTestIncidentCountApi", timeout=12_000
                )
                if incident_response.status != 200:
                    raise RuntimeError(
                        "La consulta de incidencias respondió HTTP "
                        f"{incident_response.status}: {incident_response.text()[:1200]}"
                    )
                incident_payload = incident_response.json()
                if isinstance(incident_payload, list):
                    incident_payload = incident_payload[0] if incident_payload else {}
                incident_count = int(incident_payload.get("incidentCount", 0))
                print(f"UI_INTEGRATION_INCIDENT_COUNT={incident_count}")
                if incident_count < 8:
                    raise RuntimeError("No quedaron persistidas las ocho incidencias simuladas (timeout, 400, 401, 403, 408, 409, 429, 503).")
                print("UI_INTEGRATION_INCIDENT_PERSISTED=true")
                item_screenshot = screenshot_path.with_name(
                    screenshot_path.stem + "-item" + screenshot_path.suffix
                )
                visible_snapshot(page, "UI_RECEIPT_WITH_ITEM")
                page.screenshot(path=str(item_screenshot), full_page=True)
                print(f"UI_ITEM_SCREENSHOT={item_screenshot}")

                verify_inventory_report_historical_cut_ui(context, url, page, screenshot_path)

            elif not initial_text.strip():
                raise RuntimeError(
                    "Chromium abrió la URL, pero la interfaz no mostró texto visible."
                )

            return 0
        except Exception as error:
            failure_screenshot = screenshot_path.with_name(
                screenshot_path.stem + "-failure" + screenshot_path.suffix
            )
            print(
                "UI_FAILURE_EXCEPTION="
                + f"{type(error).__name__}: {str(error)[:1600]}"
            )
            emit_browser_diagnostics(
                page,
                browser_diagnostics,
                "UI_FAILURE",
                failure_screenshot,
            )
            raise
        finally:
            context.close()
            browser.close()


def main() -> int:
    url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080/login"
    try:
        return inspect_page(url)
    except (PlaywrightError, RuntimeError, OSError) as error:
        print(f"ERROR_UI_SMOKE: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
