from __future__ import annotations

import re

BLOCKED_PATTERNS: list[re.Pattern] = [
    re.compile(r"\bhackear?\b", re.IGNORECASE),
    re.compile(r"\bsqlmap\b", re.IGNORECASE),
    re.compile(r"\bexploit\b", re.IGNORECASE),
    re.compile(r"\bmalware\b", re.IGNORECASE),
    re.compile(r"\bphishing\b", re.IGNORECASE),
    re.compile(r"(cómo|como)\s+(robar|atacar|vulnerar|infiltrar)", re.IGNORECASE),
    re.compile(r"\bsql\s*injection\b", re.IGNORECASE),
    re.compile(r"\bddos\b", re.IGNORECASE),
    re.compile(r"\bransomware\b", re.IGNORECASE),
    re.compile(r"\bcrack(ear)?\s+(contraseña|password|clave)\b", re.IGNORECASE),
]

ETHICAL_DISCLAIMER = (
    "Esta solicitud no puede ser procesada porque contiene contenido "
    "que va en contra de las politicas de uso etico del sistema. "
    "Si tienes dudas sobre productos o servicios de GM-COMPONENTS, "
    "puedes consultarme por esa via."
)


def is_safe_input(text: str) -> tuple[bool, str]:
    """Retorna (es_seguro, razon_bloqueo)."""
    for pattern in BLOCKED_PATTERNS:
        match = pattern.search(text)
        if match:
            return False, f"patron bloqueado: '{match.group()}'"
    return True, ""


def blocked_stats() -> dict:
    return {
        "total_patterns": len(BLOCKED_PATTERNS),
        "patterns": [p.pattern for p in BLOCKED_PATTERNS],
        "ethical_disclaimer": ETHICAL_DISCLAIMER,
    }