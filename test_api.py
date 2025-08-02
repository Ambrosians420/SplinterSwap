#!/usr/bin/env python3
"""
Test script for Splinterlands Trade API
This script demonstrates how to use the API endpoints
"""

import requests
import json
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test the health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_create_trade():
    """Test creating a new trade"""
    print("Testing trade creation...")
    
    trade_data = {
        "proposer": "test_user1",
        "receiver": "test_user2",
        "proposer_assets": ["card_001", "card_002"],
        "receiver_assets": ["card_003", "card_004"],
        "proposer_value": 150.0,
        "receiver_value": 150.0
    }
    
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

def test_get_trade(trade_id):
    """Test getting trade details"""
    print(f"Testing get trade {trade_id}...")
    
    response = requests.get(f"{BASE_URL}/get_trade/{trade_id}")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_list_trades():
    """Test listing trades"""
    print("Testing list trades...")
    
    # List all trades
    response = requests.get(f"{BASE_URL}/list_trades")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()
    
    # List trades for specific user
    response = requests.get(f"{BASE_URL}/list_trades?user=test_user1")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_confirm_trade(trade_id):
    """Test confirming a trade (simulated)"""
    print(f"Testing trade confirmation for trade {trade_id}...")
    
    # Note: In a real scenario, you would need valid private keys
    confirm_data = {
        "user": "test_user1",
        "is_proposer": True,
        "private_key": "test_private_key"  # This would be a real private key
    }
    
    response = requests.post(
        f"{BASE_URL}/confirm_trade/{trade_id}",
        json=confirm_data,
        headers={'Content-Type': 'application/json'}
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def test_cancel_trade(trade_id):
    """Test cancelling a trade"""
    print(f"Testing trade cancellation for trade {trade_id}...")
    
    cancel_data = {
        "user": "test_user1"
    }
    
    response = requests.post(
        f"{BASE_URL}/cancel_trade/{trade_id}",
        json=cancel_data,
        headers={'Content-Type': 'application/json'}
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    print()

def main():
    """Run all tests"""
    print("=== Splinterlands Trade API Test Suite ===")
    print(f"Testing against: {BASE_URL}")
    print()
    
    # Test health check
    test_health_check()
    
    # Test trade creation
    trade_id = test_create_trade()
    
    if trade_id:
        # Test getting trade details
        test_get_trade(trade_id)
        
        # Test listing trades
        test_list_trades()
        
        # Test trade confirmation (will fail due to invalid private key)
        test_confirm_trade(trade_id)
        
        # Test trade cancellation
        test_cancel_trade(trade_id)
    
    print("=== Test Suite Complete ===")

if __name__ == "__main__":
    main() 