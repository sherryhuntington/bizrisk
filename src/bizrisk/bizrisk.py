import os
import requests
import pandas as pd

BASE_URL = "https://api.insolvencyapi.com/v1"


def _request(endpoint, params=None):
    """
    Send an authenticated GET request to InsolvencyAPI.

    Parameters
    ----------
    endpoint : str
        API endpoint to request.
    params : dict, optional
        Query parameters to include in the request.

    Returns
    -------
    dict
        JSON response from the API.

    Raises
    ------
    ValueError
        If the INSOLVENCY_KEY environment variable is missing.
    RuntimeError
        If the API rate limit is exceeded.
    requests.HTTPError
        If the API returns another unsuccessful HTTP status.
    """

    # Read API key from environment
    api_key = os.getenv("INSOLVENCY_KEY")

    # Check whether API key exists
    if not api_key:
        raise ValueError("INSOLVENCY_KEY is not set.")

    # Create authentication headers
    headers = {"X-API-Key": api_key}

    # Construct URL
    url = BASE_URL + endpoint

    # Send GET request
    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    # Handle rate limits
    if response.status_code == 429:
        raise RuntimeError("API rate limit exceeded. Please try again later.")

    # Check other HTTP errors
    response.raise_for_status()

    # Return JSON response
    return response.json()


def search_cases(country=None, limit=25, max_pages=1):
    """
    Search corporate insolvency cases.

    Parameters
    ----------
    country : str, optional
        Two-letter country code, such as "gb" or "fr".
        If None, search across available countries.
    limit : int, default 25
        Number of records requested per page.
    max_pages : int, default 1
        Maximum number of pages to retrieve.

    Returns
    -------
    pandas.DataFrame
        Insolvency cases with nested company information
        flattened into separate columns.

    Raises
    ------
    ValueError
        If the API key is missing.
    RuntimeError
        If the API rate limit is exceeded.
    requests.HTTPError
        If the API returns another unsuccessful HTTP status.

    Examples
    --------
    >>> search_cases(country="gb", limit=10, max_pages=2)
    """

    params = {"limit": limit, "page": 1}

    if country is not None:
        params["country"] = country

    all_cases = []
    pages_fetched = 0

    while True:
        response = _request("/cases", params=params)
        cases = response["data"]

        all_cases.extend(cases)
        pages_fetched += 1

        if pages_fetched >= max_pages:
            break

        if response["meta"]["next_page"] is None:
            break

        params["page"] = response["meta"]["next_page"]

    return pd.json_normalize(all_cases, sep="_")


def get_case(case_id):
    """
    Retrieve detailed information about an insolvency case.

    Parameters
    ----------
    case_id : str
        Unique insolvency case identifier.

    Returns
    -------
    dict
        Detailed case information, including company information,
        procedure, status, dates, and available notices.

    Raises
    ------
    ValueError
        If the API key is missing.
    RuntimeError
        If the API rate limit is exceeded.
    requests.HTTPError
        If the API returns another unsuccessful HTTP status.

    Examples
    --------
    >>> get_case("cs_vjmrdxqw")
    """

    response = _request(f"/cases/{case_id}")

    return response["data"]


def search_companies(name):
    """
    Search for companies by name.

    Parameters
    ----------
    name : str
        Full or partial company name to search for.

    Returns
    -------
    pandas.DataFrame
        First page of matching company records, including
        available registration and insolvency information.

    Raises
    ------
    ValueError
        If the API key is missing.
    RuntimeError
        If the API rate limit is exceeded.
    requests.HTTPError
        If the API returns another unsuccessful HTTP status.

    Examples
    --------
    >>> search_companies("KESSIA")
    """

    params = {"q": name}

    response = _request("/companies/search", params=params)

    return pd.json_normalize(response["data"], sep="_")


def get_coverage():
    """
    Retrieve country-level insolvency data coverage.

    Returns
    -------
    pandas.DataFrame
        Available countries and their coverage information,
        including case counts and historical date ranges.

    Raises
    ------
    ValueError
        If the API key is missing.
    RuntimeError
        If the API rate limit is exceeded.
    requests.HTTPError
        If the API returns another unsuccessful HTTP status.

    Examples
    --------
    >>> get_coverage()
    """

    response = _request("/coverage")

    return pd.json_normalize(response["data"], sep="_")