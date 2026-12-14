
# bizrisk

A Python client for accessing global corporate insolvency and business risk data through InsolvencyAPI.

## Overview

bizrisk simplifies access to corporate insolvency data by providing Python functions for retrieving, searching, and organizing business insolvency records.

The package is designed for business analysts, researchers, consultants, and risk management professionals interested in corporate financial distress, market intelligence, and supplier risk assessment.

## Features

- Search corporate insolvency cases by country.
- Retrieve detailed information about individual insolvency cases.
- Search companies by name.
- Retrieve country-level data coverage.
- Automatically retrieve multiple pages of insolvency cases.
- Convert nested JSON responses into pandas DataFrames.
- Handle authentication errors, HTTP errors, and API rate limits.

## Installation

Using uv:

```bash
uv add bizrisk
```

Or using pip:

```bash
pip install bizrisk
```

## Authentication

An API key is required to access InsolvencyAPI.

Obtain an API key from:

https://insolvencyapi.com/

Set the API key as an environment variable in your terminal:

```bash
export INSOLVENCY_KEY="your_api_key"
```

The package reads the API key automatically from the environment. Never include your actual API key in source code or commit it to GitHub.

## Usage

### Import the package

```python
import bizrisk
```

### Search insolvency cases

Retrieve recent insolvency cases in the United Kingdom:

```python
cases = bizrisk.search_cases(country="gb", limit=10)
cases.head()
```

Retrieve multiple pages:

```python
cases = bizrisk.search_cases(
    country="gb",
    limit=10,
    max_pages=2
)
```

### Retrieve case details

```python
case = bizrisk.get_case("cs_vjmrdxqw")
case
```

### Search companies

```python
companies = bizrisk.search_companies("KESSIA")
companies.head()
```

### Retrieve country coverage

```python
coverage = bizrisk.get_coverage()
coverage.head()
```

## Functions

| Function | Description | Return Type |
| --- | --- | --- |
| search_cases() | Search insolvency cases with optional pagination | DataFrame |
| get_case() | Retrieve individual case details | Dictionary |
| search_companies() | Search companies by name | DataFrame |
| get_coverage() | Retrieve country-level data coverage | DataFrame |

## Business Applications

Potential applications of bizrisk include:

- Supplier financial risk assessment.
- Corporate insolvency monitoring.
- Market and industry research.
- Business due diligence.
- Consulting and business intelligence.

## API Limitations

Data availability depends on the user's InsolvencyAPI subscription.

The free developer plan provides:

- 100 API requests per day.
- 30 requests per minute.
- Up to 25 records per page.
- A 90-day activity window.

Company searches currently return the first page of matching results. Insolvency case searches support pagination through the max_pages parameter.

The package raises an error when API rate limits are exceeded.

## Development

```bash
uv sync
uv run pytest
uv run pytest --cov=bizrisk
uv run make html -C docs
uv build
```

## Testing

The package uses pytest and pytest-mock for offline unit testing.

Mock API responses allow tests to run without an internet connection or a valid API key.

Tests cover the four public functions, pagination, missing API keys, and rate-limit handling.

## Contributing

Interested in contributing? Check out the contributing guidelines. Please note that this project is released with a Code of Conduct. By contributing to this project, you agree to abide by its terms.

## License

bizrisk was created by Sherry Huntington. It is licensed under the terms of the MIT license.

## Credits

bizrisk was created with [cookiecutter](https://cookiecutter.readthedocs.io/en/latest/) and the [qmss-pkgs-cookiecutter](https://github.com/QMSS-G5072-2026/qmss-pkgs-cookiecutter) template, a uv-based fork of [py-pkgs-cookiecutter](https://github.com/py-pkgs/py-pkgs-cookiecutter).

Data is provided by [InsolvencyAPI](https://insolvencyapi.com/).
