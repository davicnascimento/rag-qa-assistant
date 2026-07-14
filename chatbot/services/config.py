import os

from dotenv import load_dotenv

load_dotenv()


def get_sim_service_url() -> str:
    """Get the SIM service URL from environment variables."""
    return os.getenv("SIM_SERVICE_URL", "http://localhost:8001")
