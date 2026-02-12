import requests
from typing import List, Optional, Tuple, Any


def _normalize_code(country_code: str) -> str:
    """Normalize user input for the API: strip whitespace and lower-case."""
    return country_code.strip()


def get_country_info(country_code):
    """Return (found, name, capitals, error).

    - If found: (True, country name, list_of_capitals, None)
    - If not found (404): (False, None, None, None)
    - On error: (False, None, None, error_message)
    """
    try:
        url = create_url(country_code)
        json_response = make_api_request(url)
        if not json_response:
            return False, None, None, None

        name, capitals = get_name_and_capitals_from_response(json_response)
        if not name:
            return False, None, capitals, 'Country name not found in API response.'

        return True, name, capitals, None

    except requests.exceptions.RequestException as re:
        return False, None, None, f'Network error: {re}'
    except ValueError as ve:
        return False, None, None, f'Invalid response: {ve}'
    except Exception as e:
        return False, None, None, f'Unexpected error: {e}'


def get_country_name(country_code: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """Compatibility wrapper that returns (found, name, error_message).

    Use `get_country_info` for capitals as well.
    """
    found, name, capitals, error = get_country_info(country_code)
    return found, name, error


def create_url(country_code: str) -> str:
    """Build the REST Countries API URL for the provided code."""
    return f'https://restcountries.com/v3.1/alpha/{country_code}'


def make_api_request(url: str) -> Any:
    """Perform the HTTP GET and return parsed JSON.

    - Returns None if the API responds with 404 (not found).
    - Raises RequestException for connection/timeouts and ValueError for
      invalid JSON shapes.
    """
    response = requests.get(url, timeout=10)
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json()


def get_name_and_capitals_from_response(json_response: Any) -> Tuple[Optional[str], List[str]]:
    """Extract the country's name and capitals from the API JSON.

    The REST Countries API typically returns a list; this function is
    defensive and will handle a single dict or unexpected shapes by
    raising ValueError with a descriptive message.
    """
    if isinstance(json_response, dict):
        data = json_response
    elif isinstance(json_response, list) and len(json_response) > 0:
        data = json_response[0]
    else:
        raise ValueError('API returned unexpected JSON structure')

    name = None
    if isinstance(data, dict) and 'name' in data and isinstance(data['name'], dict):
        name = data['name'].get('official') or data['name'].get('common')

    capitals = []
    if isinstance(data, dict):
        caps = data.get('capital')
        if isinstance(caps, list):
            capitals = [str(c).strip() for c in caps if str(c).strip()]

    return name, capitals
