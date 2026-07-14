import logging

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True,
)


def test_health(service_url="http://localhost:8000"):
    """Test the health endpoint of the SIM service."""
    r = requests.get(f"{service_url}/health")
    assert r.status_code == 200  # Check if the response status code is 200
    assert r.json() == {"status": "ok"}  # Check if the response JSON is as expected


if __name__ == "__main__":
    test_health()
    logging.info("Health endpoint test passed!")
