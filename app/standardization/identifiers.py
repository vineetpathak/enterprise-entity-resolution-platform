import re


def normalize_identifier(identifier: str) -> str:
    if not identifier:
        return ""
    value = identifier.strip().upper()
    value = re.sub(r"[^A-Z0-9]", "", value)
    return value
