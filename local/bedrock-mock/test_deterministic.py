#!/usr/bin/env python3
"""
Test script to verify deterministic behavior of Bedrock mock service
"""

import requests
import json
import time

def test_deterministic_summarization():
    """Test that the same evidence always produces the same summary"""
    
    base_url = "http://localhost:8090"
    
    # Test evidence
    evidence = [
        "Interaction: http://example.org/interaction/1 | Severity: Moderate | Mechanism: Pharmacokinetic | Evidence: Aspirin may increase the anticoagulant effect of warfarin | Source: Clinical Pharmacology | Confidence: 0.85",
        "Interaction: http://example.org/interaction/2 | Severity: Severe | Mechanism: Pharmacodynamic | Evidence: Enhanced therapeutic effect | Source: Case report | Confidence: 0.92"
    ]
    
    print("Testing deterministic summarization...")
    print(f"Evidence: {evidence}")
    print()
    
    # Test multiple times to ensure deterministic behavior
    summaries = []
    for i in range(5):
        try:
            response = requests.post(
                f"{base_url}/summarize",
                json={"evidence": evidence},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                summary = result.get('summary', '')
                summaries.append(summary)
                print(f"Attempt {i+1}: {summary}")
            else:
                print(f"Attempt {i+1}: Error {response.status_code} - {response.text}")
                
        except Exception as e:
            print(f"Attempt {i+1}: Exception - {e}")
        
        time.sleep(0.1)  # Small delay between requests
    
    print()
    
    # Check if all summaries are identical
    if len(set(summaries)) == 1:
        print("✅ PASS: All summaries are identical (deterministic)")
        return True
    else:
        print("❌ FAIL: Summaries are not identical (non-deterministic)")
        print(f"Unique summaries: {len(set(summaries))}")
        return False

def test_different_evidence():
    """Test that different evidence produces different summaries"""
    
    base_url = "http://localhost:8090"
    
    evidence_sets = [
        [
            "Interaction: test1 | Severity: Mild | Mechanism: Test | Evidence: Test evidence 1"
        ],
        [
            "Interaction: test2 | Severity: Severe | Mechanism: Different | Evidence: Test evidence 2"
        ],
        [
            "Interaction: test3 | Severity: Moderate | Mechanism: Another | Evidence: Test evidence 3"
        ]
    ]
    
    print("Testing different evidence produces different summaries...")
    
    summaries = []
    for i, evidence in enumerate(evidence_sets):
        try:
            response = requests.post(
                f"{base_url}/summarize",
                json={"evidence": evidence},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                summary = result.get('summary', '')
                summaries.append(summary)
                print(f"Evidence set {i+1}: {summary}")
            else:
                print(f"Evidence set {i+1}: Error {response.status_code}")
                
        except Exception as e:
            print(f"Evidence set {i+1}: Exception - {e}")
    
    print()
    
    # Check if summaries are different
    if len(set(summaries)) == len(summaries):
        print("✅ PASS: Different evidence produces different summaries")
        return True
    else:
        print("❌ FAIL: Some different evidence produced identical summaries")
        return False

def test_health_endpoints():
    """Test health check endpoints"""
    
    base_url = "http://localhost:8090"
    
    print("Testing health endpoints...")
    
    # Test /health
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ /health endpoint working")
        else:
            print(f"❌ /health endpoint error: {response.status_code}")
    except Exception as e:
        print(f"❌ /health endpoint exception: {e}")
    
    # Test /status
    try:
        response = requests.get(f"{base_url}/status", timeout=5)
        if response.status_code == 200:
            print("✅ /status endpoint working")
        else:
            print(f"❌ /status endpoint error: {response.status_code}")
    except Exception as e:
        print(f"❌ /status endpoint exception: {e}")

def main():
    """Run all tests"""
    print("Bedrock Mock Service - Deterministic Testing")
    print("=" * 50)
    
    # Test health endpoints first
    test_health_endpoints()
    print()
    
    # Test deterministic behavior
    deterministic_ok = test_deterministic_summarization()
    print()
    
    # Test different evidence
    different_ok = test_different_evidence()
    print()
    
    # Overall result
    if deterministic_ok and different_ok:
        print("🎉 ALL TESTS PASSED")
        return 0
    else:
        print("💥 SOME TESTS FAILED")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
