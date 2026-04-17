# AML Oversight System

An AI-Driven Oversight System for Real-Time Anomaly Detection on Financial Transactions with an Immutable Audit Trail.

## Overview

This FastAPI application provides a comprehensive solution for detecting suspicious financial transactions in real-time and maintaining an immutable audit trail of all system actions. It is designed for payment ecosystems such as pilgrimage payments, government disbursements, and consumer wallets.

### Key Features

- **Real-Time Anomaly Detection**: Uses Isolation Forest ML algorithm to identify suspicious transactions
- **Immutable Audit Trail**: SHA-256 hash-chain based audit logging that detects tampering
- **Transaction Ingestion**: Single and bulk transaction ingestion with instant anomaly scoring
- **Alert Management**: Review and categorize detected anomalies with severity levels
- **Hash Chain Verification**: Verify the integrity of the entire audit trail
- **Production-Ready**: Clean architecture, error handling, and separation of concerns

## System Architecture

```
aml_oversight/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── core/
│   │   ├── config.py           # Configuration settings
│   │   ├── database.py         # Database setup and session management
│   │   └── security.py         # Hashing and security utilities
│   ├── models/
│   │   ├── transaction.py      # Transaction ORM model
│   │   ├── alert.py            # Alert ORM model
│   │   └── audit.py            # Audit log ORM model
│   ├── schemas/
│   │   ├── transaction.py      # Transaction request/response schemas
│   │   ├── alert.py            # Alert request/response schemas
│   │   └── audit.py            # Audit request/response schemas
│   ├── services/
│   │   ├── anomaly_service.py  # Isolation Forest ML service
│   │   ├── audit_service.py    # Audit trail management
│   │   └── alert_service.py    # Alert creation and review
│   ├── routers/
│   │   ├── transactions.py     # Transaction endpoints
│   │   ├── alerts.py           # Alert endpoints
│   │   └── audit.py            # Audit endpoints
│   └── utils/
│       └── hashing.py          # Hashing utilities
└── requirements.txt
```

## Installation

### Prerequisites

- Python 3.9+
- pip

### Setup

1. Clone the repository:
```bash
cd Anomaly-Detection-FastAPI
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
```

Edit `.env` to set your configuration:
```
DATABASE_URL=sqlite:///./test.db
ENVIRONMENT=development
SECRET_KEY=your-secret-key-change-in-production
DEBUG=true
LOG_LEVEL=INFO
```

For PostgreSQL, use:
```
DATABASE_URL=postgresql://user:password@localhost:5432/aml_db
```

## Running the Server

Start the development server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

- **API Documentation**: http://localhost:8000/docs
- **Alternative Documentation**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## How Anomaly Detection Works

### IsolationForest Algorithm

The system uses scikit-learn's Isolation Forest algorithm, which is effective for anomaly detection because:

1. **Efficient**: Works well with high-dimensional data
2. **No Assumption of Data Distribution**: Doesn't assume normal or Gaussian data
3. **Scalable**: Performs well on large datasets
4. **Minimal Tuning**: Works out-of-the-box with good defaults

### Feature Engineering

The system extracts the following features from each transaction:

| Feature | Description | Range |
|---------|-------------|-------|
| Amount | Transaction amount in currency | 0-∞ |
| Wallet Type | 1 if retail_wallet, 0 otherwise | Binary |
| Transaction Type | 1 if wire_transfer, 0 otherwise | Binary |
| Transaction Type 2 | 1 if payment, 0 otherwise | Binary |
| Account Age | Days since account creation | 0-∞ |
| Country Factor | 1 if US-based, 0 otherwise | Binary |

### Anomaly Detection Process

1. **Feature Extraction**: Transaction data is converted to a feature vector
2. **Normalization**: Features are normalized using mean and standard deviation
3. **Isolation Forest**: The trained model identifies anomalies
4. **Score Conversion**: Raw scores are converted to 0-1 range using sigmoid normalization
5. **Threshold**: Transactions with score > 0.7 are flagged as suspicious

### Training

The model is trained on startup using historical transactions from the database (up to 100 records). If insufficient data exists, synthetic data is used to initialize the model.

### Example Anomaly Scenario

A $50,000 wire transfer from a retail digital wallet would typically be flagged because:
- High transaction amount (unusual for retail)
- Unusual transaction type (wire transfers are less common from retail wallets)
- Combination of features is statistically rare

## Immutable Audit Trail

### Hash Chain Design

The audit trail uses a hash chain design to detect tampering:

```
Record 1: hash1 = SHA256(actor_id:action:entity_type:entity_id:payload:0000...0)
Record 2: hash2 = SHA256(actor_id:action:entity_type:entity_id:payload:hash1)
Record 3: hash3 = SHA256(actor_id:action:entity_type:entity_id:payload:hash2)
...
```

Each record contains:
- `previous_hash`: Hash of the previous record
- `current_hash`: Hash of this record
- Audit metadata: actor_id, action, entity_type, entity_id, payload

### Audited Events

The system automatically creates audit entries for:
- Transaction creation
- Transaction viewing
- Alert creation
- Alert review/update
- Manual audit entries

### Verification

Run the verification endpoint to check for hash chain breaks:

```bash
curl http://localhost:8000/audit/verify
```

Response:
```json
{
  "is_valid": true,
  "total_records": 42,
  "broken_chains": [],
  "message": "Audit trail is valid"
}
```

## API Endpoints

### Transactions

#### POST `/transactions/ingest`
Ingest a single transaction and perform anomaly detection.

**Request:**
```json
{
  "external_transaction_id": "TXN123456",
  "account_id": "ACC789",
  "wallet_type": "retail_wallet",
  "transaction_type": "wire_transfer",
  "merchant_category": "Finance",
  "amount": 50000.00,
  "currency": "USD",
  "country": "US",
  "ip_address": "192.168.1.1",
  "device_id": "DEV123",
  "account_age_days": 365
}
```

**Response:**
```json
{
  "transaction_id": 1,
  "anomaly_score": 0.85,
  "is_flagged": true,
  "alert_id": 1
}
```

#### POST `/transactions/bulk-ingest`
Ingest multiple transactions.

**Request:**
```json
{
  "transactions": [
    { ... transaction 1 ... },
    { ... transaction 2 ... }
  ]
}
```

#### GET `/transactions`
List transactions with filtering.

**Query Parameters:**
- `skip`: Number of records to skip (default: 0)
- `limit`: Number of records to return (default: 100)
- `is_flagged`: Filter by anomaly flag (optional)
- `account_id`: Filter by account (optional)
- `wallet_type`: Filter by wallet type (optional)

#### GET `/transactions/{transaction_id}`
Get transaction details.

### Alerts

#### GET `/alerts`
List alerts with filtering.

**Query Parameters:**
- `skip`: Number of records to skip
- `limit`: Number of records to return
- `status`: Filter by status (pending, approved, dismissed, escalated)
- `severity`: Filter by severity (low, medium, high, critical)

#### GET `/alerts/{alert_id}`
Get alert details.

#### POST `/alerts/{alert_id}/review`
Review and update alert status.

**Request:**
```json
{
  "status": "approved",
  "reviewer_id": "REVIEWER001",
  "notes": "Approved after manual review. Legitimate transaction."
}
```

### Audit Trail

#### GET `/audit/trail`
Get audit log entries with filtering.

**Query Parameters:**
- `skip`: Number of records to skip
- `limit`: Number of records to return
- `entity_type`: Filter by entity type (optional)
- `entity_id`: Filter by entity ID (optional)
- `action`: Filter by action (optional)

#### GET `/audit/trail/{record_id}`
Get a single audit log entry.

#### GET `/audit/verify`
Verify hash chain integrity of the entire audit trail.

#### POST `/audit/log`
Manually create an audit entry.

**Query Parameters:**
- `actor_id`: ID of the actor performing the action
- `action`: Type of action (e.g., "manual_review")
- `entity_type`: Type of entity affected
- `entity_id`: ID of the entity (optional)
- `payload`: JSON payload with additional data (optional)

### Health & Info

#### GET `/health`
Health check endpoint.

#### GET `//`
Root information endpoint.

## Environment Variables

```
DATABASE_URL          # Database connection string (default: sqlite:///./test.db)
ENVIRONMENT           # Environment name (development/production)
SECRET_KEY            # Secret key for security (change in production!)
DEBUG                 # Enable debug mode (true/false)
LOG_LEVEL             # Logging level (DEBUG/INFO/WARNING/ERROR)
```

## Database Setup

### SQLite (Default)
No setup required. Database file is created automatically on first run.

### PostgreSQL
1. Create database:
```sql
CREATE DATABASE aml_db;
```

2. Update `.env`:
```
DATABASE_URL=postgresql://user:password@localhost:5432/aml_db
```

3. Install psycopg2 dependency (already in requirements.txt)

## Example Usage

### Python Client Example

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. Ingest a transaction
transaction_data = {
    "external_transaction_id": "TXN001",
    "account_id": "ACC001",
    "wallet_type": "retail_wallet",
    "transaction_type": "wire_transfer",
    "amount": 50000.00,
    "currency": "USD",
    "country": "US",
    "account_age_days": 365
}

response = requests.post(f"{BASE_URL}/transactions/ingest", json=transaction_data)
print("Transaction Response:", response.json())

# 2. Get alerts
response = requests.get(f"{BASE_URL}/alerts")
print("Alerts:", response.json())

# 3. Review an alert
review_data = {
    "status": "approved",
    "reviewer_id": "REVIEWER001",
    "notes": "Legitimate transaction"
}

response = requests.post(f"{BASE_URL}/alerts/1/review", json=review_data)
print("Alert Review:", response.json())

# 4. Verify audit trail
response = requests.get(f"{BASE_URL}/audit/verify")
print("Audit Verification:", response.json())
```

### CURL Examples

```bash
# Ingest transaction
curl -X POST http://localhost:8000/transactions/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "external_transaction_id": "TXN001",
    "account_id": "ACC001",
    "wallet_type": "retail_wallet",
    "transaction_type": "wire_transfer",
    "amount": 50000.00,
    "currency": "USD",
    "country": "US",
    "account_age_days": 365
  }'

# Get alerts
curl http://localhost:8000/alerts

# Review alert
curl -X POST http://localhost:8000/alerts/1/review \
  -H "Content-Type: application/json" \
  -d '{
    "status": "approved",
    "reviewer_id": "REVIEWER001",
    "notes": "Legitimate"
  }'

# Verify audit trail
curl http://localhost:8000/audit/verify

# Get audit trail
curl http://localhost:8000/audit/trail
```

## Security Considerations

1. **Change SECRET_KEY in Production**: Do not use the default secret key
2. **Use HTTPS**: Always use HTTPS in production
3. **Database Security**: Secure your database credentials
4. **Audit Access**: Restrict access to audit logs to authorized users only
5. **Regular Backups**: Maintain regular database backups
6. **Model Updates**: Periodically retrain the anomaly detection model with new data

## Performance Tuning

### Database Indexing
Indexes are automatically created on:
- `external_transaction_id`
- `account_id`, `wallet_type`
- `is_flagged`, `anomaly_score`
- Alert `status`, `severity`
- Audit `action`, `entity_type`, `entity_id`

### Connection Pooling
SQLAlchemy automatically manages connection pooling. Adjust if needed in `app/core/database.py`.

### Model Persistence
The trained Isolation Forest model is pickled and cached on disk to avoid retraining on every startup.

## Extending the System

### Adding Custom Features

Edit `AnomalyService._extract_features()` in `app/services/anomaly_service.py`:

```python
@staticmethod
def _extract_features(transaction: Transaction) -> np.ndarray:
    features = [
        float(transaction.amount),
        # Add more features here
    ]
    return np.array(features).reshape(1, -1)
```

### Plugging in LSTM Model

The anomaly detection architecture is designed to easily swap in alternative models:

```python
# In app/services/anomaly_service.py
from sklearn.ensemble import IsolationForest
# Replace with:
from your_lstm_module import LSTMAnomaly

_model = LSTMAnomaly()  # Compatible interface
```

### Adding Custom Endpoints

Create new routers in `app/routers/` and include them in `app/main.py`.

## Troubleshooting

### Import Errors
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Database Errors
Check DATABASE_URL in `.env` and ensure the database is accessible.

### Model Training Errors
Ensure there is transaction data in the database or use synthetic data (which is automatic).

### Hash Chain Verification Failures
Check the audit trail for gaps using the verify endpoint. Investigate manually created or bulk audit operations.

## License

This project is provided as-is for evaluation and development purposes.

## Support

For issues or questions, refer to the API documentation at `http://localhost:8000/docs`
