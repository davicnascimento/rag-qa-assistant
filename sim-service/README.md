# SIM Card Service

A lightweight REST API for retrieving SIM card credentials (PIN1, PUK1, status, owner) based on a phone number.

This service is designed as a simple internal data layer with **in-memory caching for fast lookups** and **CSV-based persistence**.

---

## 🧠 Architecture Overview

The service follows a simple layered design:

```bash
HTTP Layer (FastAPI)
↓
Service Layer (sim_service.py)
↓
Data Layer (credentials_store.py)
↓
CSV file (SIM_CSV_PATH)
```

On startup, the CSV dataset is loaded into memory to avoid repeated disk I/O and enable fast lookups.

---

## ⚙️ Key Design Decisions

### 1. In-memory cache

SIM credentials are loaded once at startup and stored in memory:

- Reduces latency per request
- Avoids repeated CSV parsing
- Improves scalability for read-heavy workloads

### 2. CSV as a lightweight data source

Instead of a database, credentials are stored in a CSV file:

- Simple to inspect and modify
- No external dependencies required
- Suitable for the scope of this assessment

### 3. Strict input validation

Phone numbers are validated before lookup:

- Must be numeric
- Must contain exactly 9 digits
- Invalid inputs return HTTP 400

### 4. Clear error handling model

The service explicitly distinguishes:

- `400` → invalid input format
- `404` → phone number not found

---

## 📊 Validation

Although this service is simple, several practical checks were used to validate correctness.

### 1. Functional correctness

The service was validated against the expected behavior:

- Valid 9-digit phone numbers return correct credentials
- Invalid formats return `400 Bad Request`
- Unknown numbers return `404 Not Found`
- Health endpoint confirms service availability

These cases are covered in manual and automated tests (see [`tests/README.md`](tests/README.md)).

### 2. Error handling robustness

The service was tested for:

- malformed inputs (non-numeric, wrong length)
- missing records
- service availability edge cases

Each scenario returns consistent HTTP status codes and structured responses.

---

## 🔧 Environment Setup

Create a `.env` file in the `sim-service` root directory with the following variables:

```bash
# Base URL where the SIM service is running
SIM_SERVICE_URL=http://localhost:8001

# Path to the credentials CSV file used for in-memory loading at startup
SIM_CSV_PATH=path/to/credentials.csv
```

### Environment Variables

| Variable          | Description                                                                    |
| ----------------- | ------------------------------------------------------------------------------ |
| `SIM_SERVICE_URL` | Base URL where the SIM service is hosted.                                      |
| `GROQ_MODEL`      | Path to the CSV file containing SIM credentials loaded into memory at startup. |

Ensure these variables are correctly configured before starting the service.

---

## 🚀 Setup & Launch

Requires [uv](https://docs.astral.sh/uv/):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Run the service:

```bash
cd sim-service && uv run uvicorn main:app --port 8001 --reload
```

The service will be available at:

- API: http://localhost:8001
- Docs: http://localhost:8001/docs

---

## 📡 API Endpoints

### Health Check

`GET /health`

Returns:

```json
{ "status": "ok" }
```

### Get SIM Credentials

`GET /sim/{phone_number}/credentials`

Retrieves SIM credentials for a given phone number.

Path parameter:

- phone_number (string) — must be 9 digits

#### Success response:

```json
{
  "phone_number": "915482630",
  "owner": "John Doe",
  "status": "ACTIVE",
  "pin1": "1234",
  "puk1": "98765432"
}
```

#### Error responses:

- 400 → invalid phone number format
- 404 → phone number not found
