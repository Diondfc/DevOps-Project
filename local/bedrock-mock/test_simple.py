#!/usr/bin/env python3
"""
Simple test for Bedrock mock service
"""

import json
import requests
import time

def test_service():
    """Test the bedrock mock service"""
    
    # Start the service in a subprocess
    import subprocess
    import os
    
    print("Starting Bedrock mock service...")
    
    # Change to the service directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Start the service
    process = subprocess.Popen(['python', 'app.py', '8090'], 
                             stdout=subprocess.PIPE, 
                             stderr=subprocess.PIPE)
    
    # Wait for service to start
    time.sleep(2)
    
    try:
        # Test health endpoint
        print("Testing health endpoint...")
        response = requests.get('http://localhost:8090/health', timeout=5)
        print(f"Health status: {response.status_code}")
        print(f"Health response: {response.json()}")
        
        # Test summarize endpoint
        print("\nTesting summarize endpoint...")
        evidence = [
            "Interaction: test1 | Severity: Moderate | Mechanism: Pharmacokinetic | Evidence: Test evidence 1",
            "Interaction: test2 | Severity: Severe | Mechanism: Pharmacodynamic | Evidence: Test evidence 2"
        ]
        
        response = requests.post(
            'http://localhost:8090/summarize',
            json={'evidence': evidence},
            timeout=5
        )
        
        print(f"Summarize status: {response.status_code}")
        print(f"Summarize response: {json.dumps(response.json(), indent=2)}")
        
        # Test deterministic behavior
        print("\nTesting deterministic behavior...")
        summaries = []
        for i in range(3):
            response = requests.post(
                'http://localhost:8090/summarize',
                json={'evidence': evidence},
                timeout=5
            )
            if response.status_code == 200:
                summary = response.json()['summary']
                summaries.append(summary)
                print(f"Attempt {i+1}: {summary}")
        
        if len(set(summaries)) == 1:
            print("✅ Deterministic behavior confirmed")
        else:
            print("❌ Non-deterministic behavior detected")
        
    except Exception as e:
        print(f"Error testing service: {e}")
    
    finally:
        # Stop the service
        print("\nStopping service...")
        process.terminate()
        process.wait()

if __name__ == '__main__':
    test_service()
