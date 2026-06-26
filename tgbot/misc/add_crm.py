import httpx
from typing import Any, Dict


class LeadAPIError(Exception):
    """Custom exception for Lead API errors."""
    pass


async def create_lead_async(
    name: str,
    price: int,
    status_id: int=0,
    pipeline_id: int = 10653682,
    base_url: str = "https://onlineedu.asosit.uz/api",
    timeout: int = 10,
) -> Dict[str, Any]:
    """
    Create a lead via OnlineEdu API (async version).

    :param name: Lead name
    :param price: Lead price
    :param status_id: Status ID
    :param pipeline_id: Pipeline ID
    :param base_url: API base URL
    :param timeout: Request timeout in seconds
    :return: Parsed JSON response
    :raises LeadAPIError: If request fails or response is invalid
    """
    url = f"{base_url}/leads"

    payload = {
        "name": name,
        "price": price,
        "status_id": status_id,
        "pipeline_id": pipeline_id,
    }

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                url=url,
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
    except httpx.RequestError as exc:
        raise LeadAPIError(f"Request error while creating lead: {exc}") from exc
    except httpx.HTTPStatusError as exc:
        raise LeadAPIError(
            f"HTTP error {exc.response.status_code}: {exc.response.text}"
        ) from exc

    try:
        return response.json()
    except ValueError as exc:
        raise LeadAPIError("Invalid JSON response from Lead API") from exc