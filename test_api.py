#!/usr/bin/env python
"""
Test script to verify all API endpoints work correctly
Run this after starting the server: uvicorn app.main:app --reload
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"

def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")

def test_health():
    """Test health check endpoint"""
    print_section("1. Testing Health Check")
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response:\n{json.dumps(response.json(), indent=2)}")
    return response.status_code == 200

def test_root():
    """Test root endpoint"""
    print_section("2. Testing Root Endpoint")
    
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response:\n{json.dumps(response.json(), indent=2)}")
    return response.status_code == 200

def test_ingest_transaction():
    """Test transaction ingestion"""
    print_section("3. Testing Transaction Ingestion")
    
    transaction = {
        "external_transaction_id": f"TXN_{int(time.time())}",
        "account_id": "ACC001",
        "wallet_type": "digital_wallet",
        "transaction_type": "transfer",
        "merchant_category": "retail",
        "amount": 150.00,
        "currency": "USD",
        "country": "US",
        "ip_address": "192.168.1.100",
        "device_id": "device_001",
        "account_age_days": 365,
        "transaction_frequency": 5,
        "is_international": False
    }
    
    response = requests.post(
        f"{BASE_URL}/transactions/ingest",
        json=transaction
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response:\n{json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        return response.json()["id"]
    return None

def test_ingest_anomalous_transaction():
    """Test ingestion of anomalous transaction (should trigger alert)"""
    print_section("4. Testing Anomalous Transaction (High-Risk)")
    
    transaction = {
        "external_transaction_id": f"TXNANOM_{int(time.time())}",
        "account_id": "ACC002",
        "wallet_type": "digital_wallet",
        "transaction_type": "transfer",
        "merchant_category": "wire_transfer",  # High-risk category
        "amount": 50000.00,  # High amount
        "currency": "USD",
        "country": "US",
        "ip_address": "203.0.113.50",  # Different IP
        "device_id": "device_new",  # New device
        "account_age_days": 7,  # Very new account
        "transaction_frequency": 0,  # No prior transactions
        "is_international": True  # International
    }
    
    response = requests.post(
        f"{BASE_URL}/transactions/ingest",
        json=transaction
    )
    
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Transaction ID: {data.get('id')}")
    print(f"Anomaly Score: {data.get('anomaly_score')}")
    print(f"Is Flagged: {data.get('is_flagged')}")
    
    return response.status_code == 200

def test_list_transactions():
    """Test transaction listing"""
    print_section("5. Testing List Transactions")
    
    response = requests.get(f"{BASE_URL}/transactions?limit=10")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total Transactions: {data.get('total')}")
    print(f"Items Returned: {len(data.get('items', []))}")
    
    if data.get('items'):
        print(f"\nFirst transaction:\n{json.dumps(data['items'][0], indent=2)}")
    
    return response.status_code == 200

def test_list_flagged_transactions():
    """Test filtered transaction listing"""
    print_section("6. Testing List Flagged Transactions")
    
    response = requests.get(f"{BASE_URL}/transactions?is_flagged=true")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total Flagged: {data.get('total')}")
    print(f"Items Returned: {len(data.get('items', []))}")
    
    return response.status_code == 200

def test_list_alerts():
    """Test alert listing"""
    print_section("7. Testing List Alerts")
    
    response = requests.get(f"{BASE_URL}/alerts?limit=10")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total Alerts: {data.get('total')}")
    print(f"Items Returned: {len(data.get('items', []))}")
    
    if data.get('items'):
        print(f"\nFirst alert:\n{json.dumps(data['items'][0], indent=2)}")
        return data['items'][0]['id']
    
    return None

def test_review_alert(alert_id):
    """Test alert review"""
    if not alert_id:
        print("\nSkipping alert review test (no alerts found)")
        return False
    
    print_section("8. Testing Alert Review")
    
    review = {
        "status": "escalated",
        "notes": "Manual review required - forwarding to compliance team"
    }
    
    response = requests.post(
        f"{BASE_URL}/alerts/{alert_id}/review",
        json=review
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Alert ID: {data.get('id')}")
        print(f"New Status: {data.get('status')}")
        print(f"Reviewed At: {data.get('reviewed_at')}")
        print(f"Notes: {data.get('notes')}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200

def test_list_audit_logs():
    """Test audit log listing"""
    print_section("9. Testing List Audit Logs")
    
    response = requests.get(f"{BASE_URL}/audit/trail?limit=10")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total Audit Logs: {data.get('total')}")
    print(f"Items Returned: {len(data.get('items', []))}")
    
    if data.get('items'):
        audit_log = data['items'][0]
        print(f"\nFirst audit log:")
        print(f"  ID: {audit_log.get('id')}")
        print(f"  Action: {audit_log.get('action')}")
        print(f"  Actor: {audit_log.get('actor_id')}")
        print(f"  Entity: {audit_log.get('entity_type')} {audit_log.get('entity_id')}")
        print(f"  Hash: {audit_log.get('current_hash')[:16]}...")
    
    return response.status_code == 200

def test_verify_audit_trail():
    """Test audit trail verification"""
    print_section("10. Testing Audit Trail Verification")
    
    response = requests.get(f"{BASE_URL}/audit/verify")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"\nHash Chain Verification Result:")
    print(f"  Valid: {data.get('is_valid')} ✓" if data.get('is_valid') else f"  Valid: {data.get('is_valid')} ✗")
    print(f"  Total Records: {data.get('total_records')}")
    print(f"  Message: {data.get('message')}")
    
    return response.status_code == 200

def test_bulk_ingest():
    """Test bulk transaction ingestion"""
    print_section("11. Testing Bulk Transaction Ingestion")
    
    transactions = {
        "transactions": [
            {
                "external_transaction_id": f"BULK_{int(time.time())}_1",
                "account_id": "ACC003",
                "wallet_type": "digital_wallet",
                "transaction_type": "payment",
                "merchant_category": "e_commerce",
                "amount": 99.99,
                "currency": "USD",
                "country": "US",
                "ip_address": "192.168.1.101",
                "device_id": "device_002",
                "account_age_days": 180,
                "transaction_frequency": 10,
                "is_international": False
            },
            {
                "external_transaction_id": f"BULK_{int(time.time())}_2",
                "account_id": "ACC003",
                "wallet_type": "digital_wallet",
                "transaction_type": "payment",
                "merchant_category": "e_commerce",
                "amount": 45.50,
                "currency": "USD",
                "country": "US",
                "ip_address": "192.168.1.101",
                "device_id": "device_002",
                "account_age_days": 180,
                "transaction_frequency": 11,
                "is_international": False
            }
        ]
    }
    
    response = requests.post(
        f"{BASE_URL}/transactions/bulk-ingest",
        json=transactions
    )
    
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total: {data.get('total')}")
    print(f"Successful: {data.get('successful')}")
    print(f"Failed: {data.get('failed')}")
    
    return response.status_code == 200

def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("  AML OVERSIGHT SYSTEM - API ENDPOINT TEST SUITE")
    print("  Make sure the server is running: uvicorn app.main:app --reload")
    print("="*80)
    
    # List of tests
    tests = [
        ("Health Check", test_health),
        ("Root Endpoint", test_root),
        ("Single Transaction", test_ingest_transaction),
        ("Anomalous Transaction", test_ingest_anomalous_transaction),
        ("List Transactions", test_list_transactions),
        ("List Flagged Transactions", test_list_flagged_transactions),
        ("List Alerts", test_list_alerts),
        ("Bulk Ingest", test_bulk_ingest),
        ("Audit Logs", test_list_audit_logs),
        ("Verify Audit Trail", test_verify_audit_trail),
    ]
    
    results = []
    transaction_id = None
    
    try:
        # First, run tests that don't depend on others
        for name, test_func in tests[:2]:
            result = test_func()
            results.append((name, result))
        
        # Then run transaction tests
        for name, test_func in tests[2:4]:
            result = test_func()
            results.append((name, result))
        
        # Then list tests
        for name, test_func in tests[4:6]:
            result = test_func()
            results.append((name, result))
        
        # Test bulk ingest
        result = test_bulk_ingest()
        results.append(("Bulk Ingest", result))
        
        # List alerts and review if any exist
        alert_id = test_list_alerts()
        results.append(("List Alerts", alert_id is not None))
        
        if alert_id:
            result = test_review_alert(alert_id)
            results.append(("Review Alert", result))
        
        # Test audit trail
        for name, test_func in tests[8:]:
            result = test_func()
            results.append((name, result))
        
    except requests.exceptions.ConnectionError:
        print("\n" + "="*80)
        print("✗ ERROR: Could not connect to server")
        print("Make sure the server is running:")
        print("  cd /Users/faisal/Documents/RND/Anomaly-Detection-FastAPI")
        print("  uvicorn app.main:app --reload")
        print("="*80)
        return
    
    # Summary
    print_section("TEST SUMMARY")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:8} - {name}")
    
    print(f"\n{'='*80}")
    print(f"Results: {passed}/{total} tests passed")
    print(f"{'='*80}\n")
    
    if passed == total:
        print("✓ All tests passed! System is working correctly.")
    else:
        print(f"✗ {total - passed} test(s) failed. Check the output above for details.")

if __name__ == "__main__":
    main()
