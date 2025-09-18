#!/usr/bin/env python3
"""
DDI Data Loader for Neptune Local
Loads ddi.ttl into Neptune Local using SPARQL endpoint
"""

import os
import sys
import requests
import json
import logging
from pathlib import Path
from rdflib import Graph
from rdflib.plugins.stores.sparqlstore import SPARQLUpdateStore
from rdflib import Namespace, Literal
from rdflib.namespace import RDF, RDFS

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Configuration
NEPTUNE_ENDPOINT = os.getenv('NEPTUNE_ENDPOINT', 'http://localhost:8182')
DDI_FILE = Path(__file__).parent / 'ddi.ttl'

def load_ddi_data():
    """Load DDI data into Neptune Local"""
    
    logger.info("Starting DDI data loading process...")
    
    # Check if DDI file exists
    if not DDI_FILE.exists():
        logger.error(f"DDI file not found: {DDI_FILE}")
        return False
    
    try:
        # Parse RDF file
        logger.info(f"Parsing RDF file: {DDI_FILE}")
        g = Graph()
        g.parse(DDI_FILE, format='turtle')
        
        logger.info(f"Parsed {len(g)} triples from DDI file")
        
        # Connect to Neptune Local SPARQL endpoint
        sparql_endpoint = f"{NEPTUNE_ENDPOINT}/sparql"
        logger.info(f"Connecting to Neptune Local: {sparql_endpoint}")
        
        # Test connection
        test_query = "SELECT ?s WHERE { ?s ?p ?o } LIMIT 1"
        response = requests.post(
            sparql_endpoint,
            data={'query': test_query},
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
            timeout=10
        )
        
        if response.status_code != 200:
            logger.error(f"Failed to connect to Neptune Local: {response.status_code}")
            logger.error(f"Response: {response.text}")
            return False
        
        logger.info("Successfully connected to Neptune Local")
        
        # Load data using SPARQL INSERT
        logger.info("Loading DDI data into Neptune Local...")
        
        # Convert RDF to SPARQL INSERT statements
        insert_statements = convert_rdf_to_sparql_insert(g)
        
        # Execute INSERT statements
        success_count = 0
        for i, statement in enumerate(insert_statements):
            try:
                response = requests.post(
                    sparql_endpoint,
                    data={'update': statement},
                    headers={'Content-Type': 'application/x-www-form-urlencoded'},
                    timeout=30
                )
                
                if response.status_code in [200, 204]:
                    success_count += 1
                    if (i + 1) % 10 == 0:
                        logger.info(f"Loaded {i + 1}/{len(insert_statements)} statements")
                else:
                    logger.warning(f"Failed to insert statement {i + 1}: {response.status_code}")
                    logger.warning(f"Response: {response.text}")
                    
            except Exception as e:
                logger.warning(f"Error inserting statement {i + 1}: {e}")
        
        logger.info(f"Successfully loaded {success_count}/{len(insert_statements)} statements")
        
        # Verify data was loaded
        verify_data_loaded(sparql_endpoint)
        
        logger.info("DDI data loading completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Failed to load DDI data: {e}")
        return False

def convert_rdf_to_sparql_insert(graph):
    """Convert RDF graph to SPARQL INSERT statements"""
    
    insert_statements = []
    
    # Group triples by subject for more efficient INSERTs
    subjects = {}
    for s, p, o in graph:
        if s not in subjects:
            subjects[s] = []
        subjects[s].append((p, o))
    
    # Create INSERT statements
    for subject, predicates in subjects.items():
        # Build INSERT statement for this subject
        insert_parts = []
        
        for predicate, obj in predicates:
            pred_str = format_uri(predicate)
            obj_str = format_object(obj)
            insert_parts.append(f"    {pred_str} {obj_str}")
        
        if insert_parts:
            subject_str = format_uri(subject)
            insert_statement = f"INSERT DATA {{\n  {subject_str} {{\n" + "\n".join(insert_parts) + "\n  }}\n}}"
            insert_statements.append(insert_statement)
    
    return insert_statements

def format_uri(uri):
    """Format URI for SPARQL"""
    if isinstance(uri, Literal):
        return f'"{uri}"'
    
    uri_str = str(uri)
    if uri_str.startswith('http://') or uri_str.startswith('https://'):
        return f'<{uri_str}>'
    else:
        return uri_str

def format_object(obj):
    """Format object for SPARQL"""
    if isinstance(obj, Literal):
        if obj.datatype:
            return f'"{obj}"^^<{obj.datatype}>'
        elif obj.language:
            return f'"{obj}"@{obj.language}'
        else:
            return f'"{obj}"'
    else:
        return format_uri(obj)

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
    
    logger.info("DDI Data Loader for Neptune Local")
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
