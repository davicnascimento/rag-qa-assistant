import logging

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True,
)


def test_not_found_phone_number(service_url="http://localhost:8000"):
    """Test the not found phone number endpoint of the SIM service."""
    r = requests.get(f"{service_url}/sim/123456789/credentials")
    assert r.status_code == 404  # Check if the response status code is 404
    assert r.json() == {
        "detail": "SIM credentials not found"
    }  # Check if the response JSON is as expected


if __name__ == "__main__":
    test_not_found_phone_number()
    logging.info("Not found phone number endpoint test passed!")
