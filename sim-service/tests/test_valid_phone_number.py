import logging

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True,
)


def test_valid_phone_number(service_url="http://localhost:8000"):
    """Test the valid phone number endpoint of the SIM service."""
    r = requests.get(f"{service_url}/sim/915482630/credentials")
    assert r.status_code == 200  # Check if the response status code is 200
    assert r.json() == {
        "phone_number": "915482630",
        "owner": "Ana Martins",
        "status": "active",
        "pin1": "4821",
        "puk1": "56129384",
    }  # Check if the response JSON is as expected


if __name__ == "__main__":
    test_valid_phone_number()
    logging.info("Valid phone number endpoint test passed!")
