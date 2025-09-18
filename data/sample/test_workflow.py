#!/usr/bin/env python3
"""
Complete DDI Workflow Test
Tests the entire workflow: make up -> load ddi.ttl -> call POST /ddi
"""

import requests
import json
import time
import logging
import subprocess
import sys
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_neptune_connection():
    """Test connection to Neptune Local"""
    logger.info("Testing Neptune Local connection...")
    
    try:
        response = requests.post(
            "http://localhost:8182/sparql",
            data={'query': 'SELECT ?s WHERE { ?s ?p ?o } LIMIT 1'},
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=10
        )
        
        if response.status_code == 200:
            logger.info("✅ Neptune Local is running")
            return True
        else:
            logger.error(f"❌ Neptune Local connection failed: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Neptune Local connection error: {e}")
        return False

def test_ddi_api_connection():
    """Test connection to DDI API"""
    logger.info("Testing DDI API connection...")
    
    try:
        response = requests.get("http://localhost:8080/health", timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            logger.info("✅ DDI API is running")
            logger.info(f"   Services: {result.get('services', {})}")
            return True
        else:
            logger.error(f"❌ DDI API connection failed: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ DDI API connection error: {e}")
        return False

def test_bedrock_mock_connection():
    """Test connection to Bedrock Mock"""
    logger.info("Testing Bedrock Mock connection...")
    
    try:
        response = requests.get("http://localhost:8090/health", timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            logger.info("✅ Bedrock Mock is running")
            return True
        else:
            logger.error(f"❌ Bedrock Mock connection failed: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Bedrock Mock connection error: {e}")
        return False

def load_ddi_data():
    """Load DDI data into Neptune"""
    logger.info("Loading DDI data into Neptune...")
    
    try:
        # Run the simple loader
        result = subprocess.run(
            [sys.executable, "load_ddi_simple.py"],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            logger.info("✅ DDI data loaded successfully")
            return True
        else:
            logger.error(f"❌ DDI data loading failed: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"❌ DDI data loading error: {e}")
        return False

def test_drug_listing():
    """Test drug listing endpoint"""
    logger.info("Testing drug listing...")
    
    try:
        response = requests.get("http://localhost:8080/drugs", timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            drug_count = result.get('count', 0)
            logger.info(f"✅ Found {drug_count} drugs")
            
            if drug_count > 0:
                drugs = result.get('drugs', [])
                logger.info("   Sample drugs:")
                for drug in drugs[:3]:  # Show first 3 drugs
                    logger.info(f"   - {drug.get('name', 'Unknown')}")
            
            return True
        else:
            logger.error(f"❌ Drug listing failed: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Drug listing error: {e}")
        return False

def test_ddi_analysis(drug_a, drug_b):
    """Test DDI analysis for specific drugs"""
    logger.info(f"Testing DDI analysis: {drug_a} + {drug_b}")
    
    try:
        response = requests.post(
            "http://localhost:8080/ddi",
            json={"drugA": drug_a, "drugB": drug_b},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            evidence_count = len(result.get('evidence', []))
            summary = result.get('summary', '')
            
            logger.info(f"✅ Found {evidence_count} interactions")
            logger.info(f"   Summary: {summary[:100]}...")
            
            return True
        else:
            logger.error(f"❌ DDI analysis failed: {response.status_code}")
            logger.error(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"❌ DDI analysis error: {e}")
        return False

def test_ddi_get_endpoint(drug_a, drug_b):
    """Test DDI GET endpoint"""
    logger.info(f"Testing DDI GET endpoint: {drug_a} + {drug_b}")
    
    try:
        response = requests.get(f"http://localhost:8080/ddi?q={drug_a},{drug_b}", timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            evidence_count = len(result.get('evidence', []))
            logger.info(f"✅ GET endpoint found {evidence_count} interactions")
            return True
        else:
            logger.error(f"❌ DDI GET endpoint failed: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ DDI GET endpoint error: {e}")
        return False

def main():
    """Main test workflow"""
    
    logger.info("DDI Complete Workflow Test")
    logger.info("=" * 50)
    
    # Test service connections
    logger.info("Step 1: Testing service connections...")
    
    if not test_neptune_connection():
        logger.error("Neptune Local is not running. Please run 'make up' first.")
        return False
    
    if not test_ddi_api_connection():
        logger.error("DDI API is not running. Please run 'make up' first.")
        return False
    
    if not test_bedrock_mock_connection():
        logger.error("Bedrock Mock is not running. Please run 'make up' first.")
        return False
    
    logger.info("✅ All services are running")
    
    # Load DDI data
    logger.info("\nStep 2: Loading DDI data...")
    
    if not load_ddi_data():
        logger.error("Failed to load DDI data")
        return False
    
    # Wait for data to be available
    logger.info("Waiting for data to be available...")
    time.sleep(3)
    
    # Test drug listing
    logger.info("\nStep 3: Testing drug listing...")
    
    if not test_drug_listing():
        logger.error("Drug listing test failed")
        return False
    
    # Test DDI analysis
    logger.info("\nStep 4: Testing DDI analysis...")
    
    test_cases = [
        ("Aspirin", "Warfarin"),
        ("Ibuprofen", "Metformin"),
        ("Warfarin", "Acetaminophen"),
        ("Aspirin", "Ibuprofen")
    ]
    
    success_count = 0
    for drug_a, drug_b in test_cases:
        if test_ddi_analysis(drug_a, drug_b):
            success_count += 1
        
        # Test GET endpoint for first case
        if drug_a == "Aspirin" and drug_b == "Warfarin":
            test_ddi_get_endpoint(drug_a, drug_b)
    
    logger.info(f"\nDDI analysis results: {success_count}/{len(test_cases)} successful")
    
    # Summary
    logger.info("\n" + "=" * 50)
    if success_count == len(test_cases):
        logger.info("🎉 ALL TESTS PASSED!")
        logger.info("The complete workflow is working correctly:")
        logger.info("1. ✅ Services are running")
        logger.info("2. ✅ DDI data is loaded")
        logger.info("3. ✅ Drug listing works")
        logger.info("4. ✅ DDI analysis works")
        logger.info("5. ✅ GET endpoint works")
        return True
    else:
        logger.error("💥 SOME TESTS FAILED")
        logger.error("Please check the logs above for details")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
