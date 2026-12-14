import bizrisk
import pandas as pd
import pytest


def test_version_is_defined():
    assert isinstance(bizrisk.__version__, str)


def test_get_coverage(mocker):
    """Test country coverage without calling the real API."""

    mocker.patch(
        "bizrisk.bizrisk._request",
        return_value={
            "data": [
                {"country": "gb", "name": "United Kingdom"},
                {"country": "fr", "name": "France"}
            ]
        }
    )

    result = bizrisk.get_coverage()

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert result["country"].tolist() == ["gb", "fr"]


def test_get_case(mocker):
    """Test retrieving individual case details."""

    mocker.patch(
        "bizrisk.bizrisk._request",
        return_value={
            "data": {
                "id": "cs_001",
                "country": "gb",
                "company": {"name": "Company A"}
            }
        }
    )

    result = bizrisk.get_case("cs_001")

    assert isinstance(result, dict)
    assert result["id"] == "cs_001"
    assert result["company"]["name"] == "Company A"


def test_search_companies(mocker):
    """Test searching for companies by name."""

    mocker.patch(
        "bizrisk.bizrisk._request",
        return_value={
            "data": [
                {"country": "gb", "name": "Company A"}
            ]
        }
    )

    result = bizrisk.search_companies("Company A")

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 1
    assert result["name"].iloc[0] == "Company A"


def test_search_cases(mocker):
    """Test searching and flattening insolvency cases."""

    mocker.patch(
        "bizrisk.bizrisk._request",
        return_value={
            "data": [
                {
                    "id": "cs_001",
                    "country": "gb",
                    "company": {"name": "Company A"}
                }
            ],
            "meta": {"next_page": None}
        }
    )

    result = bizrisk.search_cases(country="gb")

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 1
    assert result["company_name"].iloc[0] == "Company A"


def test_pagination(mocker):
    """Test retrieving multiple pages of insolvency cases."""

    response1 = {
        "data": [
            {
                "id": "cs_001",
                "company": {"name": "Company A"}
            }
        ],
        "meta": {"next_page": 2}
    }

    response2 = {
        "data": [
            {
                "id": "cs_002",
                "company": {"name": "Company B"}
            }
        ],
        "meta": {"next_page": None}
    }

    mock_request = mocker.patch(
        "bizrisk.bizrisk._request",
        side_effect=[response1, response2]
    )

    result = bizrisk.search_cases(
        country="gb",
        limit=1,
        max_pages=2
    )

    assert len(result) == 2
    assert result["company_name"].tolist() == [
        "Company A", "Company B"
    ]
    assert mock_request.call_count == 2


def test_missing_api_key(mocker):
    """Test the error when an API key is missing."""

    mocker.patch(
        "bizrisk.bizrisk.os.getenv",
        return_value=None
    )

    with pytest.raises(ValueError):
        bizrisk.get_coverage()


def test_rate_limit(mocker):
    """Test the error when the API rate limit is exceeded."""

    mocker.patch(
        "bizrisk.bizrisk.os.getenv",
        return_value="fake_api_key"
    )

    response = mocker.Mock()
    response.status_code = 429

    mocker.patch(
        "bizrisk.bizrisk.requests.get",
        return_value=response
    )

    with pytest.raises(RuntimeError):
        bizrisk.get_coverage()