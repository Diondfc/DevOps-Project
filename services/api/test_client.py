#!/usr/bin/env python3
"""
Test client for DDI API
"""

import requests
import json
import sys

API_BASE_URL = "http://localhost:8080"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_ddi_post():
    """Test DDI POST endpoint"""
    print("\nTesting DDI POST endpoint...")
    try:
        data = {
            "drugA": "Aspirin",
            "drugB": "Warfarin"
        }
        response = requests.post(f"{API_BASE_URL}/ddi", json=data)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_ddi_get():
    """Test DDI GET endpoint"""
    print("\nTesting DDI GET endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/ddi?q=Aspirin,Warfarin")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_drugs():
    """Test drugs endpoint"""
    print("\nTesting drugs endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/drugs")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    """Run all tests"""
    print("DDI API Test Client")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health),
        ("DDI POST", test_ddi_post),
        ("DDI GET", test_ddi_get),
        ("Drugs List", test_drugs)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"Test {name} failed with exception: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 50)
    print("Test Results:")
    for name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    print(f"\nOverall: {'PASS' if all_passed else 'FAIL'}")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
