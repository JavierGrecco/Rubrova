"""Resolve the native lsFusion Security membership properties from Reflection names.

Reflection canonical names include the complete parameter signature. In particular,
Security.mainRole has a User data property and a CustomUser overload; callers must
select the User data property rather than accepting the overload by prefix.
"""

from __future__ import annotations

from typing import Mapping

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
