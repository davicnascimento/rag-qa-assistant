import csv
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

from entities.sim import SimCredentials, SimStatus

load_dotenv()

logger = logging.getLogger(__name__)

# Variable that stores the loaded credentials in memory for faster access
_CREDENTIALS_CACHE: dict[str, SimCredentials] | None = None


def validate_phone_number(phone_number: str) -> bool:
    """
    Validate the phone number in format
    and length.
    """
    return phone_number.isdigit() and len(phone_number) == 9


def _parse_row(row: dict[str, str]) -> SimCredentials:
    """
    Parse a row from the CSV file and
    return a SimCredentials object.
    """
    return SimCredentials(
        phone_number=row["phone_number"],
        owner=row["owner"],
        status=SimStatus(row["status"]),
        pin1=row["pin1"],
        puk1=row["puk1"],
    )


def load_credentials() -> dict[str, SimCredentials]:
    """
    Load SIM credentials from a CSV file
    and return a dictionary mapping phone
    numbers to SimCredentials objects.
    """
    global _CREDENTIALS_CACHE

    csv_path = Path(os.getenv("SIM_CSV_PATH"))

    # Check if credentials are already loaded
    if _CREDENTIALS_CACHE is None:
        credentials = {}
        if not csv_path.exists():  # Check if the CSV file exists
            _CREDENTIALS_CACHE = credentials
            return _CREDENTIALS_CACHE  # return empty credentials

        with csv_path.open(encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    sim = _parse_row(row)  # Parse the row into a SimCredentials object
                    credentials[sim.phone_number] = sim  # Store the credentials in the dict
                except Exception as e:
                    logger.warning("Error parsing row %s: %s", row, e)  # Log the error
                    continue  # Skip invalid rows

        _CREDENTIALS_CACHE = credentials  # Cache the loaded credentials in memory
    return _CREDENTIALS_CACHE


def get_by_phone_number(phone_number: str) -> SimCredentials | None:
    """
    Retrieve SIM credentials for the given
    phone number.

    Can return 3 possible results:
    - SimCredentials object if the phone number is found in the store
    - None if the phone number is not found
    - Raise HTTPException with status code 400 if the phone number format is invalid
    """

    # Validate phone number format
    if not validate_phone_number(phone_number):
        raise ValueError("Invalid phone number format. Must be 9 digits.")

    credentials = load_credentials()
    return credentials.get(phone_number)
