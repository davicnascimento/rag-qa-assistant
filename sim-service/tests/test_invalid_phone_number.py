import logging

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True,
)


def test_invalid_phone_number(service_url="http://localhost:8000"):
    """Test the invalid phone number endpoint of the SIM service."""
    r = requests.get(f"{service_url}/sim/1234567890/credentials")
    assert r.status_code == 400  # Check if the response status code is 400
    assert r.json() == {
        "detail": "Invalid phone number format. Must be 9 digits."
    }  # Check if the response JSON is as expected


if __name__ == "__main__":
    test_invalid_phone_number()
    logging.info("Invalid phone number endpoint test passed!")
