from fastapi import APIRouter

from entities.sim import SimCredentials
from services.sim_service import get_credentials

router = APIRouter(prefix="/sim", tags=["SIM"])


@router.get(
    "/{phone_number}/credentials",
    response_model=SimCredentials,
    summary="Get PIN and PUK for a phone number",
)
def get_sim_credentials(phone_number: str):
    """
    Retrieve PIN1 and PUK1 codes for the SIM card associated with the given
    phone number.

    - **phone_number**: National format, digits only (e.g. `912000001`)
    """
    return get_credentials(phone_number)
