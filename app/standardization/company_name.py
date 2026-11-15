import re

LEGAL_SUFFIX_REPLACEMENTS = {
    "limited": "ltd",
    "ltd.": "ltd",
    "ltd": "ltd",
    "llc": "llc",
    "inc": "inc",
    "inc.": "inc",
    "corp": "corp",
    "corp.": "corp",
    "corporation": "corp",
    "private limited": "pvt ltd",
    "pvt ltd": "pvt ltd",
    "pvt. ltd.": "pvt ltd",
}


def normalize_company_name(name: str) -> str:
    value = (name or "").strip().lower()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    for key, replacement in LEGAL_SUFFIX_REPLACEMENTS.items():
        value = re.sub(rf"\b{re.escape(key)}\b", replacement, value)
    return value
