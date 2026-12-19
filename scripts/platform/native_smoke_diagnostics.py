#!/usr/bin/env python3
"""Summarize SQL/runtime diagnostics from a Rubrova native smoke log.

The report deliberately stores normalized SQL templates, not literal values from
the executed statements. SQL categories are mutually exclusive so their counts
sum to the total number of timeout log entries.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Iterable


CATEGORY_ORDER = (
    "outgoing_payment",
    "icon_search",
    "inventory_cost",
    "reflection_metadata",
    "authentication_session_security",
    "invoicing_other",
    "other",
)

SQL_TIMEOUT_MARKER = "SQLTimeoutException"
SQL_STATEMENT_MARKER = "TIMEOUT TIMEOUT"
CASH_EXPENSE_FIXTURE_MARKER = "gasto de prueba rubrova ci - limpieza"
CASH_EXPENSE_FIXTURE_IDENTITY_PREFIX = "rubrova-ci-"


def is_native_smoke_fixture(statement: str, log_line: str = "") -> bool:
    """Recognize smoke-fixture SQL by its synthetic document marker or CI login context."""
    folded = statement.casefold()
    has_fixture_sql_marker = (
        CASH_EXPENSE_FIXTURE_MARKER in folded
        or CASH_EXPENSE_FIXTURE_IDENTITY_PREFIX in folded
    )
    has_ci_login_context = re.search(
        r"\\bCI (?:Owner|Manager|Cashier|Accountant|Auditor)\\s+-\\s+",
        log_line,
        flags=re.IGNORECASE,
    ) is not None
    return has_fixture_sql_marker or has_ci_login_context


def security_has_user_role_reference_count(statement: str) -> int:
    """Count the full SQL, not only the shortened template shown in the report."""
    return statement.casefold().count("security_has_user_userrole")


def normalize_sql_template(statement: str) -> str:
    """Remove generated aliases and literal values to create stable fingerprints."""
    value = statement.strip()
    value = re.sub(r"\bw\d+w\d+LEALIAS\b", "wXLEALIAS", value, flags=re.IGNORECASE)
    value = re.sub(r"\bw\d+[tw]\d+\b", "wXtX", value, flags=re.IGNORECASE)
    value = re.sub(r"\bt_\d+\b", "t_N", value, flags=re.IGNORECASE)
    value = re.sub(r"'(?:''|[^'])*'", "'?'", value)
    value = re.sub(r"(?<![A-Za-z_])\d+(?:\.\d+)?(?![A-Za-z_])", "N", value)
    return re.sub(r"\s+", " ", value).strip()


def classify_sql_statement(statement: str) -> str:
    """Assign one primary category to a generated SQL statement."""
    folded = statement.casefold()
    if "invoicing_outgoingpayment" in folded or "_auto_invoicing_outgoingpayment" in folded:
        return "outgoing_payment"
    if "ts_rank" in folded or "icon_" in folded:
        return "icon_search"
    if any(token in folded for token in ("inventory_", "itemcost", "item_cost", "costledger")):
        return "inventory_cost"
    if "reflection_" in folded or "propertygroup" in folded or "navigatorelement" in folded:
        return "reflection_metadata"
    if any(token in folded for token in ("authentication_", "security_", "retail_session", "systemevents_")):
        return "authentication_session_security"
    if any(token in folded for token in ("invoicing_", "outgoingpayment", "incomingpayment")):
        return "invoicing_other"
    return "other"


def _sql_statement_from_line(line: str) -> str | None:
    if SQL_TIMEOUT_MARKER not in line:
        return None
    if SQL_STATEMENT_MARKER in line:
        statement = line.split(SQL_STATEMENT_MARKER, 1)[1].strip()
        return statement or None
    return None


def summarize_diagnostic_text(text: str, source_name: str = "native-diagnostics.log") -> dict:
    lines = text.splitlines()
    timeouts: list[str] = []
    signatures: Counter[tuple[str, str, str]] = Counter()
    signature_metadata: dict[tuple[str, str, str], dict[str, int | bool]] = {}
    categories: Counter[str] = Counter()
    outgoing_payment_contexts: Counter[str] = Counter()

    for line in lines:
        statement = _sql_statement_from_line(line)
        if statement is None:
            continue
        timeouts.append(statement)
        category = classify_sql_statement(statement)
        template = normalize_sql_template(statement)
        fingerprint = hashlib.sha256(template.encode("utf-8")).hexdigest()
        signature_key = (category, fingerprint, template[:320])
        signatures[signature_key] += 1
        metadata = signature_metadata.setdefault(
            signature_key,
            {
                "securityHasUserRoleReferences": security_has_user_role_reference_count(template),
                "observedInNativeSmokeFixture": False,
            },
        )
        metadata["observedInNativeSmokeFixture"] = bool(
            metadata["observedInNativeSmokeFixture"]
            or is_native_smoke_fixture(statement, line)
        )
        categories[category] += 1
        if category == "outgoing_payment":
            context = (
                "native_smoke_fixture"
                if is_native_smoke_fixture(statement, line)
                else "unattributed_outgoing_payment"
            )
            outgoing_payment_contexts[context] += 1

    update_conflicts = sum("UPDATE_CONFLICT" in line for line in lines)
    serialization_conflicts = sum(
        "could not serialize access" in line.casefold() for line in lines
    )
    database_already_exists = sum(
        bool(re.search(r"""database ["']rubrova_dev["'] already exists""", line, re.IGNORECASE))
        for line in lines
    )
    missing_dumb_relation = sum(
        bool(re.search(r"""relation ["']dumb["'] does not exist""", line, re.IGNORECASE))
        for line in lines
    )
    cancelled_statements = sum(
        "canceling statement due to user request" in line.casefold() for line in lines
    )

    top_signatures = [
        {
            "category": category,
            "count": count,
            "sha256": fingerprint,
            "normalizedSqlTemplate": template,
            **signature_metadata[(category, fingerprint, template)],
        }
        for (category, fingerprint, template), count in sorted(
            signatures.items(), key=lambda item: (-item[1], item[0][0], item[0][1])
        )[:20]
    ]

    return {
        "schemaVersion": 1,
        "sourceFile": source_name,
        "available": True,
        "lineCount": len(lines),
        "counts": {
            "sqlTimeoutExceptions": len(timeouts),
            "updateConflicts": update_conflicts,
            "serializationConflicts": serialization_conflicts,
            "databaseAlreadyExists": database_already_exists,
            "missingDumbRelation": missing_dumb_relation,
            "cancelledStatements": cancelled_statements,
        },
        "sqlTimeoutsByCategory": {
            category: categories.get(category, 0) for category in CATEGORY_ORDER
        },
        "uniqueSqlSignatures": len(signatures),
        "outgoingPaymentTimeoutsByContext": {
            "native_smoke_fixture": outgoing_payment_contexts.get(
                "native_smoke_fixture", 0
            ),
            "unattributed_outgoing_payment": outgoing_payment_contexts.get(
                "unattributed_outgoing_payment", 0
            ),
        },
        "topSqlSignatures": top_signatures,
        "notes": [
            "Las categorías SQL son excluyentes: cada timeout se cuenta una sola vez.",
            "Las firmas guardan plantillas normalizadas; no se conservan literales ni valores de las consultas originales.",
            "Un timeout no demuestra por sí solo un fallo funcional ni una autorización incorrecta.",
        ],
    }


def analyze_diagnostic_file(input_path: Path) -> dict:
    if not input_path.is_file():
        return {
            "schemaVersion": 1,
            "sourceFile": input_path.name,
            "available": False,
            "lineCount": 0,
            "counts": {
                "sqlTimeoutExceptions": 0,
                "updateConflicts": 0,
                "serializationConflicts": 0,
                "databaseAlreadyExists": 0,
                "missingDumbRelation": 0,
                "cancelledStatements": 0,
            },
            "sqlTimeoutsByCategory": {category: 0 for category in CATEGORY_ORDER},
            "uniqueSqlSignatures": 0,
            "outgoingPaymentTimeoutsByContext": {
                "native_smoke_fixture": 0,
                "unattributed_outgoing_payment": 0,
            },
            "topSqlSignatures": [],
            "notes": ["No se encontró el log de diagnóstico; el resumen se conserva como no disponible."],
        }
    return summarize_diagnostic_text(
        input_path.read_text(encoding="utf-8", errors="replace"),
        input_path.name,
    )


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Resume timeouts SQL y conflictos del smoke nativo de Rubrova."
    )
    parser.add_argument("input_log", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)

    summary = analyze_diagnostic_file(args.input_log)
    output_path = args.output or args.input_log.with_name("native-diagnostics-summary.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        "RUBROVA_NATIVE_SQL_DIAGNOSTICS_SUMMARY="
        + json.dumps(summary["counts"], ensure_ascii=False, sort_keys=True)
    )
    print(f"RUBROVA_NATIVE_SQL_DIAGNOSTICS_ARTIFACT={output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
