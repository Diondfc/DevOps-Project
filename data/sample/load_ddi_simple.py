#!/usr/bin/env python3
"""
Simple DDI Data Loader for Neptune Local
Loads ddi.ttl into Neptune Local using HTTP file upload
"""

import os
import sys
import requests
import json
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration
NEPTUNE_ENDPOINT = os.getenv('NEPTUNE_ENDPOINT', 'http://localhost:8182')
DDI_FILE = Path(__file__).parent / 'ddi.ttl'

def load_ddi_data():
    """Load DDI data into Neptune Local using file upload"""
    
    logger.info("Starting DDI data loading process...")
    
    # Check if DDI file exists
    if not DDI_FILE.exists():
        logger.error(f"DDI file not found: {DDI_FILE}")
        return False
    
    try:
        # Read the Turtle file
        with open(DDI_FILE, 'r', encoding='utf-8') as f:
            turtle_content = f.read()
        
        logger.info(f"Read {len(turtle_content)} characters from {DDI_FILE}")
        
        # Test Neptune connection
        test_url = f"{NEPTUNE_ENDPOINT}/sparql"
        test_query = "SELECT ?s WHERE { ?s ?p ?o } LIMIT 1"
        
        logger.info(f"Testing connection to Neptune Local: {test_url}")
        response = requests.post(
            test_url,
            data={'query': test_query},
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=10
        )
        
        if response.status_code != 200:
            logger.error(f"Failed to connect to Neptune Local: {response.status_code}")
            logger.error(f"Response: {response.text}")
            return False
        
        logger.info("Successfully connected to Neptune Local")
        
        # Load data using SPARQL INSERT with the Turtle content
        logger.info("Loading DDI data into Neptune Local...")
        
        # Create SPARQL INSERT statement with the Turtle data
        insert_query = f"""
        INSERT DATA {{
        {turtle_content}
        }}
        """
        
        # Execute the INSERT
        response = requests.post(
            test_url,
            data={'update': insert_query},
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=60
        )
        
        if response.status_code in [200, 204]:
            logger.info("✅ Successfully loaded DDI data into Neptune Local")
        else:
            logger.error(f"❌ Failed to load data: {response.status_code}")
            logger.error(f"Response: {response.text}")
            return False
        
        # Verify data was loaded
        verify_data_loaded(test_url)
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to load DDI data: {e}")
        return False

def verify_data_loaded(sparql_endpoint):
    """Verify that data was loaded successfully"""
    
    logger.info("Verifying data was loaded...")
    
    # Count total triples
    count_query = "SELECT (COUNT(*) as ?count) WHERE { ?s ?p ?o }"
    response = requests.post(
        sparql_endpoint,
        data={'query': count_query},
        headers={'Content-Type': 'application/x-www-form-urlencoded'},
        timeout=10
    )
    
    if response.status_code == 200:
        result = response.json()
        count = result['results']['bindings'][0]['count']['value']
        logger.info(f"Total triples in Neptune: {count}")
    
    # Count drugs
    drugs_query = """
    PREFIX drug: <http://example.org/drug#>
    SELECT (COUNT(DISTINCT ?drug) as ?count) WHERE {
        ?drug a drug:Drug
    }
    """
    response = requests.post(
        sparql_endpoint,
        data={'query': drugs_query},
        headers={'Content-Type': 'application/x-www-form-urlencoded'},
        timeout=10
    )
    
    if response.status_code == 200:
        result = response.json()
        count = result['results']['bindings'][0]['count']['value']
        logger.info(f"Drugs loaded: {count}")
    
    # Count interactions
    interactions_query = """
    PREFIX ddi: <http://example.org/ddi#>
    SELECT (COUNT(DISTINCT ?interaction) as ?count) WHERE {
        ?interaction a ddi:DrugDrugInteraction
    }
    """
    response = requests.post(
        sparql_endpoint,
        data={'query': interactions_query},
        headers={'Content-Type': 'application/x-www-form-urlencoded'},
        timeout=10
    )
    
    if response.status_code == 200:
        result = response.json()
        count = result['results']['bindings'][0]['count']['value']
        logger.info(f"Drug interactions loaded: {count}")

def test_ddi_api():
    """Test the DDI API with loaded data"""
    
    logger.info("Testing DDI API with loaded data...")
    
    api_url = "http://localhost:8080"
    
    # Test health check
    try:
        response = requests.get(f"{api_url}/health", timeout=5)
        if response.status_code == 200:
            logger.info("✅ DDI API health check passed")
        else:
            logger.warning(f"❌ DDI API health check failed: {response.status_code}")
            return False
    except Exception as e:
        logger.warning(f"❌ DDI API health check error: {e}")
        return False
    
    # Test drug listing
    try:
        response = requests.get(f"{api_url}/drugs", timeout=10)
        if response.status_code == 200:
            result = response.json()
            logger.info(f"✅ Found {result['count']} drugs in API")
        else:
            logger.warning(f"❌ Drug listing failed: {response.status_code}")
    except Exception as e:
        logger.warning(f"❌ Drug listing error: {e}")
    
    # Test DDI analysis
    test_cases = [
        ("Aspirin", "Warfarin"),
        ("Ibuprofen", "Metformin"),
        ("Warfarin", "Acetaminophen")
    ]
    
    for drug_a, drug_b in test_cases:
        try:
            response = requests.post(
                f"{api_url}/ddi",
                json={"drugA": drug_a, "drugB": drug_b},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"✅ DDI analysis for {drug_a} + {drug_b}: {len(result['evidence'])} interactions found")
                logger.info(f"   Summary: {result['summary'][:100]}...")
            else:
                logger.warning(f"❌ DDI analysis failed for {drug_a} + {drug_b}: {response.status_code}")
                
        except Exception as e:
            logger.warning(f"❌ DDI analysis error for {drug_a} + {drug_b}: {e}")
    
    return True

def main():
    """Main function"""
    
    logger.info("Simple DDI Data Loader for Neptune Local")
    logger.info("=" * 50)
    
    # Load DDI data
    if not load_ddi_data():
        logger.error("Failed to load DDI data")
        sys.exit(1)
    
    # Wait a moment for data to be available
    import time
    time.sleep(2)
    
    # Test DDI API
    if not test_ddi_api():
        logger.warning("DDI API testing had issues, but data loading completed")
    
    logger.info("DDI data loading and testing completed!")

if __name__ == '__main__':
    main()
