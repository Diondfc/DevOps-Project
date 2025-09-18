#!/usr/bin/env python3
"""
Test script to verify DDI API endpoints work with Postman collection
"""

import requests
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_health_endpoint():
    """Test GET /health endpoint"""
    logger.info("Testing GET /health endpoint...")
    
    try:
        response = requests.get("http://localhost:8080/health", timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            logger.info("✅ Health check passed")
            logger.info(f"   Status: {result.get('status')}")
            logger.info(f"   Services: {result.get('services', {})}")
            return True
        else:
            logger.error(f"❌ Health check failed: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Health check error: {e}")
        return False

def test_ddi_post_endpoint():
    """Test POST /ddi endpoint"""
    logger.info("Testing POST /ddi endpoint...")
    
    test_cases = [
        {"drugA": "Aspirin", "drugB": "Warfarin"},
        {"drugA": "Ibuprofen", "drugB": "Metformin"},
        {"drugA": "Warfarin", "drugB": "Acetaminophen"}
    ]
    
    success_count = 0
    for i, test_case in enumerate(test_cases, 1):
        try:
            response = requests.post(
                "http://localhost:8080/ddi",
                json=test_case,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                evidence_count = len(result.get('evidence', []))
                logger.info(f"✅ Test {i}: {test_case['drugA']} + {test_case['drugB']} - {evidence_count} interactions")
                success_count += 1
            else:
                logger.error(f"❌ Test {i} failed: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Test {i} error: {e}")
    
    logger.info(f"POST /ddi results: {success_count}/{len(test_cases)} successful")
    return success_count == len(test_cases)

def test_ddi_get_endpoint():
    """Test GET /ddi endpoint"""
    logger.info("Testing GET /ddi endpoint...")
    
    test_cases = [
        "Aspirin,Warfarin",
        "Ibuprofen,Metformin",
        "Warfarin,Acetaminophen"
    ]
    
    success_count = 0
    for i, query in enumerate(test_cases, 1):
        try:
            response = requests.get(f"http://localhost:8080/ddi?q={query}", timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                evidence_count = len(result.get('evidence', []))
                logger.info(f"✅ Test {i}: {query} - {evidence_count} interactions")
                success_count += 1
            else:
                logger.error(f"❌ Test {i} failed: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ Test {i} error: {e}")
    
    logger.info(f"GET /ddi results: {success_count}/{len(test_cases)} successful")
    return success_count == len(test_cases)

def test_drugs_endpoint():
    """Test GET /drugs endpoint"""
    logger.info("Testing GET /drugs endpoint...")
    
    try:
        response = requests.get("http://localhost:8080/drugs", timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            drug_count = result.get('count', 0)
            drugs = result.get('drugs', [])
            
            logger.info(f"✅ Found {drug_count} drugs")
            logger.info("   Sample drugs:")
            for drug in drugs[:3]:
                logger.info(f"   - {drug.get('name', 'Unknown')}")
            
            return True
        else:
            logger.error(f"❌ Drug listing failed: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Drug listing error: {e}")
        return False

def test_error_handling():
    """Test error handling endpoints"""
    logger.info("Testing error handling...")
    
    # Test missing drugA
    try:
        response = requests.post(
            "http://localhost:8080/ddi",
            json={"drugB": "Warfarin"},
            timeout=5
        )
        
        if response.status_code == 400:
            logger.info("✅ Missing drugA returns 400")
        else:
            logger.warning(f"⚠️ Missing drugA returned {response.status_code}")
    except Exception as e:
        logger.error(f"❌ Missing drugA test error: {e}")
    
    # Test same drug
    try:
        response = requests.post(
            "http://localhost:8080/ddi",
            json={"drugA": "Aspirin", "drugB": "Aspirin"},
            timeout=5
        )
        
        if response.status_code == 400:
            logger.info("✅ Same drug returns 400")
        else:
            logger.warning(f"⚠️ Same drug returned {response.status_code}")
    except Exception as e:
        logger.error(f"❌ Same drug test error: {e}")
    
    # Test invalid GET query
    try:
        response = requests.get("http://localhost:8080/ddi?q=Aspirin", timeout=5)
        
        if response.status_code == 400:
            logger.info("✅ Invalid GET query returns 400")
        else:
            logger.warning(f"⚠️ Invalid GET query returned {response.status_code}")
    except Exception as e:
        logger.error(f"❌ Invalid GET query test error: {e}")
    
    return True

def main():
    """Main test function"""
    
    logger.info("DDI API Postman Collection Test")
    logger.info("=" * 50)
    
    # Test all endpoints
    tests = [
        ("Health Check", test_health_endpoint),
        ("DDI POST", test_ddi_post_endpoint),
        ("DDI GET", test_ddi_get_endpoint),
        ("Drug Listing", test_drugs_endpoint),
        ("Error Handling", test_error_handling)
    ]
    
    results = []
    for test_name, test_func in tests:
        logger.info(f"\n--- {test_name} ---")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"Test {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    logger.info("\n" + "=" * 50)
    logger.info("Test Results:")
    
    passed = 0
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        logger.info(f"{test_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\nOverall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        logger.info("🎉 All tests passed! Postman collection should work correctly.")
        return True
    else:
        logger.error("💥 Some tests failed. Check the logs above for details.")
        return False

if __name__ == '__main__':
    import sys
    success = main()
    sys.exit(0 if success else 1)
