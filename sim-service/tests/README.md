# SIM Service Tests

This folder contains automated and manual checks for the SIM service.

## Prerequisites

Create a `.env` file in the `sim-service` folder with the running service endpoint:

```bash
# tests/.env
SERVICE_URL='http://localhost:8001'

SIM_CSV_PATH=path/to/credentials.csv
```

## Start the SIM service

Open one terminal and run:

```bash
cd sim-service && uv run uvicorn main:app --port 8001 --reload
```

## Run the automated tests

Open another terminal and run:

```bash
# Activate the virtual environment
cd sim-service && .\.venv\Scripts\activate

# Run all tests
python run_all_tests.py
```

The automated checks cover:

- health endpoint
- valid phone number
- invalid phone number
- phone number not found

## Manual checks

Use these example phone numbers from [`sim-service/data/credentials.csv`](../data/credentials.csv) :

```powershell
curl http://localhost:8001/health
# -> {"status":"ok"}

curl http://localhost:8001/sim/915482630/credentials
# -> 200 JSON with phone_number, owner, status, pin1, puk1

curl http://localhost:8001/sim/abc/credentials
# -> 400 invalid phone number

curl http://localhost:8001/sim/999999999/credentials
# -> 404 not found
```

## Notes

- The service must be running before you try the manual checks.
- `run_all_tests.py` runs the test functions directly, so it is useful when you want a single command.
