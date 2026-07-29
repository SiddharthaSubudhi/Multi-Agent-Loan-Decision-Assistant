#!/usr/bin/env python3
"""
Test script to verify MySQL data insertion is working
Run this to confirm the fix is working
"""

import sys
sys.path.insert(0, '/home/ubuntu/Desktop/Project/loan-ai-agent/backend')

from db.mysql_client import save_decision
import json
from datetime import datetime

def test_insert():
    """Test inserting a sample decision record"""

    # Sample state data (mimics what notification_agent receives)
    test_state = {
        "application": {
            "application_id": "TEST_APP_001",
            "applicant_id": "TEST_APL_001",
            "applicant_name": "Test User",
            "annual_income": 75000,
            "loan_amount": 50000,
        },
        "profile_summary": "Test applicant profile",
        "income_stability_score": 0.85,
        "employment_risk": "Low",
        "dti_ratio": 2.1,
        "risk_score": 0.28,
        "decision": "APPROVED",
        "confidence": 0.72,
        "explanation": "Test explanation - Application meets all criteria for approval."
    }

    print("=" * 70)
    print("MYSQL DATA INSERTION TEST")
    print("=" * 70)
    print("\n📝 Test Data:")
    print(json.dumps(test_state, indent=2, default=str))

    print("\n🔄 Attempting to insert record...")
    try:
        row_id = save_decision(test_state)
        print(f"\n✅ SUCCESS! Record inserted with ID: {row_id}")
        print(f"   Application ID: {test_state['application']['application_id']}")
        print(f"   Decision: {test_state['decision']}")
        print(f"   Risk Score: {test_state['risk_score']}")
        print(f"   DTI Ratio: {test_state['dti_ratio']}")
        print(f"   Confidence: {test_state['confidence']}")

    except Exception as e:
        print(f"\n❌ FAILED! Error: {e}")
        print(f"   Type: {type(e).__name__}")
        return False

    print("\n" + "=" * 70)
    print("Verifying data in database...")
    print("=" * 70)

    # Verify by querying the database
    try:
        import mysql.connector
        from config import Config

        conn = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME
        )
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM loan_decisions WHERE application_id = %s",
            (test_state['application']['application_id'],)
        )
        result = cursor.fetchone()

        if result:
            print("\n✅ Record found in database!")
            print("\nRecord Details:")
            for key, value in result.items():
                print(f"   {key}: {value}")
        else:
            print("\n❌ Record not found in database!")
            return False

        cursor.close()
        conn.close()

    except Exception as e:
        print(f"\n❌ Verification failed: {e}")
        return False

    print("\n" + "=" * 70)
    print("✅ TEST PASSED - MySQL insertion is working correctly!")
    print("=" * 70)
    return True

if __name__ == "__main__":
    try:
        success = test_insert()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test script error: {e}")
        sys.exit(1)
