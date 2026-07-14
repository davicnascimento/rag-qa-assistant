import logging
import os

from dotenv import load_dotenv
from test_health_status import test_health
from test_invalid_phone_number import test_invalid_phone_number
from test_not_found_phone_number import test_not_found_phone_number
from test_valid_phone_number import test_valid_phone_number

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True,
)

if __name__ == "__main__":
    service_url = os.getenv("SERVICE_URL")

    test_health(service_url)
    logging.info("Health endpoint test passed!")

    test_valid_phone_number(service_url)
    logging.info("Valid phone number endpoint test passed!")

    test_invalid_phone_number(service_url)
    logging.info("Invalid phone number endpoint test passed!")

    test_not_found_phone_number(service_url)
    logging.info("Not found phone number endpoint test passed!")
