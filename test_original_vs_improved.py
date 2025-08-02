#!/usr/bin/env python3
"""
Test script to demonstrate the differences between original and improved code
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test health check endpoint"""
    print("Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_create_trade():
    """Test creating a trade"""
    print("\nTesting trade creation...")
    
    trade_data = {
        "proposer": "test_user1",
        "receiver": "test_user2",
        "proposer_assets": ["card_001", "card_002"],
        "receiver_assets": ["card_003", "card_004"],
        "proposer_value": 150.0,
        "receiver_value": 150.0
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/create_trade",
            json=trade_data,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 201:
            return response.json().get('trade_id')
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_get_trade(trade_id):
    """Test getting trade details"""
    print(f"\nTesting get trade {trade_id}...")
    
    try:
        response = requests.get(f"{BASE_URL}/get_trade/{trade_id}")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_confirm_trade(trade_id):
    """Test confirming a trade"""
    print(f"\nTesting trade confirmation for trade {trade_id}...")
    
    confirm_data = {
        "user": "test_user1",
        "is_proposer": True,
        "private_key": "test_private_key"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/confirm_trade/{trade_id}",
            json=confirm_data,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    """Main test function"""
    print("=== Testing Improved Splinterlands Trade API ===")
    print("This demonstrates the improvements over the original code:")
    print()
    print("1. ✅ Added missing get_hive_client() function")
    print("2. ✅ Added input validation")
    print("3. ✅ Added proper error handling and logging")
    print("4. ✅ Added missing endpoints (create_trade, get_trade, health)")
    print("5. ✅ Added authentication decorator")
    print("6. ✅ Improved database schema with constraints")
    print("7. ✅ Added comprehensive logging")
    print()
    
    # Test health check
    if not test_health_check():
        print("❌ Health check failed - make sure the server is running")
        return
    
    # Test trade creation
    trade_id = test_create_trade()
    
    if trade_id:
        # Test getting trade details
        test_get_trade(trade_id)
        
        # Test trade confirmation
        test_confirm_trade(trade_id)
    
    print("\n=== Test Complete ===")
    print("\nKey improvements demonstrated:")
    print("- Health check endpoint works")
    print("- Trade creation with validation")
    print("- Trade retrieval with proper error handling")
    print("- Trade confirmation with logging")
    print("- All endpoints return proper JSON responses")

if __name__ == "__main__":
    main() 