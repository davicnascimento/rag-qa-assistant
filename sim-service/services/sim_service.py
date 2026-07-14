from fastapi import HTTPException

from entities.sim import SimCredentials
from services.credentials_store import get_by_phone_number


def get_credentials(phone_number: str) -> SimCredentials:
    """
    Retrieve credentials for the given phone number.
    """

    try:
        # Get credentials from the credentials store
        credentials = get_by_phone_number(phone_number)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err

    # Verify if credentials were found for the phone number
    if credentials is None:
        raise HTTPException(status_code=404, detail="SIM credentials not found")
    return credentials  # Return the credentials if found
