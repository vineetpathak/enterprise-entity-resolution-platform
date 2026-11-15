from app.standardization.address import normalize_address
from app.standardization.company_name import normalize_company_name
from app.standardization.identifiers import normalize_identifier
from app.standardization.website import normalize_website


def test_company_name_normalization_removes_punctuation_and_suffixes():
    assert normalize_company_name("Northwind Traders Limited") == "northwind traders ltd"
    assert normalize_company_name("BluePeak Energy LLC") == "bluepeak energy llc"


def test_address_normalization_reduces_common_abbreviations():
    assert normalize_address("123 Main Street, Suite 200") == "123 main st ste 200"


def test_identifier_normalization_removes_separators():
    assert normalize_identifier("abc-123 / xyz") == "ABC123XYZ"


def test_website_normalization_strips_www_and_trailing_path():
    assert normalize_website("www.northwindtraders.com/path?utm=123") == "https://northwindtraders.com"
