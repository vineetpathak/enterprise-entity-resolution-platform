import re

ABBREVIATIONS = {
    "street": "st",
    "st.": "st",
    "avenue": "ave",
    "ave.": "ave",
    "road": "rd",
    "rd.": "rd",
    "boulevard": "blvd",
    "blvd.": "blvd",
    "suite": "ste",
    "ste.": "ste",
}


def normalize_address(address: str) -> str:
    if not address:
        return ""
    value = address.strip().lower()
    value = value.replace("#", " ")
    value = value.replace(",", " ")
    value = re.sub(r"[^a-z0-9\s.-]", " ", value)
    value = re.sub(r"\s+", " ", value)
    for key, replacement in ABBREVIATIONS.items():
        value = value.replace(key, replacement)
    return value.strip()
