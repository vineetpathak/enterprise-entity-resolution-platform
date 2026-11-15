from urllib.parse import urlparse


def normalize_website(website: str) -> str:
    if not website:
        return ""
    value = website.strip().lower()
    if not value.startswith(("http://", "https://")):
        value = "https://" + value
    parsed = urlparse(value)
    netloc = parsed.netloc.replace("www.", "")
    clean = parsed._replace(netloc=netloc, path="", params="", query="")
    return clean.geturl().rstrip("/")
