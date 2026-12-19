"""Resolve the native lsFusion Security membership properties from Reflection names.

Reflection canonical names include the complete parameter signature. In particular,
Security.mainRole has a User data property and a CustomUser overload; callers must
select the User data property rather than accepting the overload by prefix.
"""

from __future__ import annotations

from typing import Mapping

NATIVE_PERMISSION_VALUES = frozenset({"permit", "forbid", "default"})


def normalize_security_permission_name(
    value: str, *, allow_empty: bool = False
) -> str | None:
    """Normalize staticName() output for the native Security.Permission enum.

    Reflection may export an enum as Security_Permission.permit. A missing
    direct rule is an empty string and an absent effective rule is represented
    by the caller as default. Accept only this native enum prefix (or a bare
    member) so unrelated static names fail closed.
    """
    raw = str(value or "").strip()
    if not raw:
        if allow_empty:
            return None
        raise ValueError("El permiso nativo efectivo no puede estar vacío.")

    if "." in raw:
        prefix, member = raw.rsplit(".", 1)
        if prefix.casefold() != "security_permission":
            raise ValueError(
                f"Nombre cualificado inesperado para Security.Permission: {raw!r}"
            )
    else:
        member = raw

    normalized = member.casefold()
    if normalized not in NATIVE_PERMISSION_VALUES:
        raise ValueError(f"Valor desconocido para Security.Permission: {raw!r}")
    return normalized


NATIVE_SECURITY_MEMBERSHIP_PROPERTY_NAMES = {
    "directMembership": "Security.in[Authentication.CustomUser,Security.UserRole]",
    "mainRole": "Security.mainRole[Authentication.User]",
}


def resolve_native_security_membership_properties(
    properties: Mapping[str, Mapping[str, str]],
) -> list[dict[str, str]]:
    """Return the exact native membership properties or explain which are missing."""
    missing = [
        canonical_name
        for canonical_name in NATIVE_SECURITY_MEMBERSHIP_PROPERTY_NAMES.values()
        if canonical_name not in properties
    ]
    if missing:
        raise ValueError(
            "Reflection no publicó las propiedades nativas esperadas de Security "
            "con su firma completa: " + ", ".join(missing)
        )

    return [
        {
            "canonicalName": canonical_name,
            "caption": properties[canonical_name].get("caption", ""),
        }
        for canonical_name in NATIVE_SECURITY_MEMBERSHIP_PROPERTY_NAMES.values()
    ]
