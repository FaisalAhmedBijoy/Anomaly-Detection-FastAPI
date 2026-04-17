#!/usr/bin/env python
"""Project structure verification and documentation"""
import os
from pathlib import Path

def verify_structure():
    """Verify project structure matches specification"""
    
    base_path = Path("/Users/faisal/Documents/RND/Anomaly-Detection-FastAPI")
    
    required_structure = {
        "app": {
            "main.py": "FastAPI entry point",
            "__init__.py": "App package init",
            "core": {
                "__init__.py": "Core package init",
                "config.py": "Configuration management",
                "database.py": "SQLAlchemy setup",
                "deps.py": "Dependency injection",
                "logging.py": "Logging configuration",
                "security.py": "Security utilities",
            },
            "modules": {
                "__init__.py": "Modules package init",
                "transaction": {
                    "__init__.py": "Transaction module init",
                    "model.py": "Transaction ORM model",
                    "schema.py": "Transaction Pydantic schemas",
                    "service.py": "Transaction business logic",
                    "routes.py": "Transaction API endpoints",
                },
                "alert": {
                    "__init__.py": "Alert module init",
                    "model.py": "Alert ORM model",
                    "schema.py": "Alert Pydantic schemas",
                    "service.py": "Alert business logic",
                    "routes.py": "Alert API endpoints",
                },
                "audit": {
                    "__init__.py": "Audit module init",
                    "model.py": "AuditLog ORM model",
                    "schema.py": "AuditLog Pydantic schemas",
                    "service.py": "Audit business logic",
                    "routes.py": "Audit API endpoints",
                },
            },
            "utils": {
                "__init__.py": "Utils package init",
                "hashing.py": "SHA-256 hashing & chain verification",
                "ml.py": "ML model & anomaly detection",
            },
        },
        "requirements.txt": "Python dependencies",
        ".env.example": "Environment configuration template",
        "README.md": "Project documentation",
    }
    
    def check_path(path, structure, prefix=""):
        """Recursively check directory structure"""
        all_good = True
        
        for item, description in structure.items():
            full_path = path / item
            item_prefix = f"{prefix}/{item}" if prefix else item
            
            if isinstance(description, dict):
                # It's a directory
                if not full_path.exists() or not full_path.is_dir():
                    print(f"✗ Missing directory: {item_prefix}/")
                    all_good = False
                else:
                    print(f"✓ {item_prefix}/")
                    # Recursively check contents
                    if not check_path(full_path, description, item_prefix):
                        all_good = False
            else:
                # It's a file
                if not full_path.exists() or not full_path.is_file():
                    print(f"✗ Missing file: {item_prefix}")
                    all_good = False
                else:
                    file_size = full_path.stat().st_size
                    print(f"✓ {item_prefix} ({file_size} bytes) - {description}")
        
        return all_good
    
    print("=" * 80)
    print("PROJECT STRUCTURE VERIFICATION")
    print("=" * 80)
    print()
    
    if check_path(base_path, required_structure):
        print()
        print("=" * 80)
        print("✓ ALL FILES PRESENT - Project structure is correct!")
        print("=" * 80)
        return True
    else:
        print()
        print("=" * 80)
        print("✗ SOME FILES MISSING - Check structure above")
        print("=" * 80)
        return False


def print_project_tree():
    """Print the project tree"""
    print()
    print("=" * 80)
    print("PROJECT TREE")
    print("=" * 80)
    print("""
aml_oversight/
├── app/
│   ├── main.py                      # FastAPI application entry point
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py               # Configuration management (BaseSettings)
│   │   ├── database.py             # SQLAlchemy engine, SessionLocal, Base
│   │   ├── deps.py                 # Dependency injection (get_db, current_user)
│   │   ├── logging.py              # Logging configuration
│   │   └── security.py             # JWT and security utilities
│   ├── modules/
│   │   ├── __init__.py
│   │   ├── transaction/
│   │   │   ├── __init__.py
│   │   │   ├── model.py            # Transaction SQLAlchemy ORM model
│   │   │   ├── schema.py           # Pydantic schemas (Create, Response, List)
│   │   │   ├── service.py          # Business logic (create, get, list)
│   │   │   └── routes.py           # FastAPI router with endpoints
│   │   ├── alert/
│   │   │   ├── __init__.py
│   │   │   ├── model.py            # Alert SQLAlchemy ORM model
│   │   │   ├── schema.py           # Pydantic schemas
│   │   │   ├── service.py          # Business logic (create, review, get)
│   │   │   └── routes.py           # FastAPI router with endpoints
│   │   └── audit/
│   │       ├── __init__.py
│   │       ├── model.py            # AuditLog SQLAlchemy model (hash-chain)
│   │       ├── schema.py           # Pydantic schemas
│   │       ├── service.py          # Audit logging with hash verification
│   │       └── routes.py           # FastAPI router with endpoints
│   └── utils/
│       ├── __init__.py
│       ├── hashing.py              # SHA-256 hashing & chain verification
│       └── ml.py                   # IsolationForest anomaly detector
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment variables template
├── README.md                        # Complete documentation
└── [SQLite DB file created at runtime]
    """)


def print_endpoints():
    """Print all API endpoints"""
    print()
    print("=" * 80)
    print("API ENDPOINTS")
    print("=" * 80)
    print("""
TRANSACTIONS:
  POST   /transactions/ingest             - Ingest single transaction
  POST   /transactions/bulk-ingest        - Ingest multiple transactions
  GET    /transactions                    - List transactions (with filters)
  GET    /transactions/{transaction_id}   - Get transaction details

ALERTS:
  GET    /alerts                          - List alerts (with filters)
  GET    /alerts/{alert_id}               - Get alert details
  POST   /alerts/{alert_id}/review        - Review and update alert status

AUDIT TRAIL:
  GET    /audit/trail                     - List audit logs (with filters)
  GET    /audit/trail/{record_id}         - Get audit record
  GET    /audit/verify                    - Verify hash-chain integrity

HEALTH:
  GET    /health                          - Health check
  GET    /                                - API info

DOCUMENTATION:
  GET    /docs                            - Swagger UI
  GET    /redoc                           - ReDoc
  GET    /openapi.json                    - OpenAPI schema
    """)


def print_features():
    """Print key features"""
    print()
    print("=" * 80)
    print("KEY FEATURES")
    print("=" * 80)
    print("""
✓ REAL-TIME ANOMALY DETECTION
  - Isolation Forest ML algorithm
  - 7-feature transaction analysis
  - Configurable anomaly threshold
  - Automatic alert generation
  - Extensible for LSTM/other models

✓ IMMUTABLE AUDIT TRAIL
  - SHA-256 hash-chain verification
  - Append-only design (no modifications)
  - Tamper detection via /audit/verify
  - Comprehensive event logging
  - All sensitive actions recorded

✓ PRODUCTION ARCHITECTURE
  - Modular structure (transaction/alert/audit)
  - Clean separation of concerns
  - Dependency injection
  - Environment-based configuration
  - Comprehensive error handling
  - Structured logging (file + console)
  - CORS enabled

✓ DATABASE FLEXIBILITY
  - SQLite (default, for development)
  - PostgreSQL (for production)
  - Easy database migration
  - Automatic table creation
  - Index optimization

✓ API QUALITY
  - RESTful design
  - Request/response validation via Pydantic
  - Comprehensive filtering and pagination
  - Swagger UI documentation
  - Error responses with details
  - Health check endpoint
    """)


def print_quick_start():
    """Print quick start guide"""
    print()
    print("=" * 80)
    print("QUICK START")
    print("=" * 80)
    print("""
1. INSTALL DEPENDENCIES
   $ pip install -r requirements.txt

2. CONFIGURE ENVIRONMENT (optional)
   $ cp .env.example .env
   # Edit .env if needed

3. RUN THE SERVER
   $ uvicorn app.main:app --reload

4. ACCESS THE API
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc
   - API: http://localhost:8000

5. TEST WITH CURL
   $ curl -X POST "http://localhost:8000/transactions/ingest" \\
     -H "Content-Type: application/json" \\
     -d '{...transaction_data...}'

6. VERIFY AUDIT TRAIL
   $ curl -X GET "http://localhost:8000/audit/verify"
    """)


if __name__ == "__main__":
    success = verify_structure()
    print_project_tree()
    print_endpoints()
    print_features()
    print_quick_start()
    print()
    print("=" * 80)
    if success:
        print("✓ Project is ready to run!")
        print("=" * 80)
        print("\nTo start the server:")
        print("  cd /Users/faisal/Documents/RND/Anomaly-Detection-FastAPI")
        print("  uvicorn app.main:app --reload")
    else:
        print("✗ Project structure needs attention")
        print("=" * 80)
