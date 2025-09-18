"""
Drug-Drug Interaction (DDI) API
Flask application for analyzing drug interactions using Neptune and Bedrock
"""

import os
import json
import logging
import requests
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from SPARQLWrapper import SPARQLWrapper, JSON
from typing import List, Dict, Any, Optional

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration from environment variables
NEPTUNE_ENDPOINT = os.getenv('NEPTUNE_ENDPOINT', 'http://localhost:8182')
BEDROCK_ENDPOINT = os.getenv('BEDROCK_ENDPOINT', 'http://localhost:8090')
AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
FLASK_PORT = int(os.getenv('FLASK_PORT', '8080'))
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# Set logging level
logging.getLogger().setLevel(getattr(logging, LOG_LEVEL.upper()))

class SPARQLClient:
    """SPARQL client for querying Neptune"""
    
    def __init__(self, endpoint: str):
        self.endpoint = endpoint
        self.sparql = SPARQLWrapper(endpoint)
        self.sparql.setReturnFormat(JSON)
    
    def query(self, query: str) -> List[Dict[str, Any]]:
        """Execute SPARQL query and return results"""
        try:
            self.sparql.setQuery(query)
            results = self.sparql.query().convert()
            
            # Extract bindings from SPARQL results
            bindings = results.get('results', {}).get('bindings', [])
            
            # Convert to simple dictionary format
            formatted_results = []
            for binding in bindings:
                result = {}
                for var, value in binding.items():
                    result[var] = value.get('value', '')
                formatted_results.append(result)
            
            logger.info(f"SPARQL query executed successfully, returned {len(formatted_results)} results")
            return formatted_results
            
        except Exception as e:
            logger.error(f"SPARQL query failed: {e}")
            raise

class BedrockClient:
    """Client for Bedrock summarization service"""
    
    def __init__(self, endpoint: str):
        self.endpoint = endpoint
    
    def summarize(self, evidence: List[str], max_length: int = 200) -> str:
        """Summarize evidence using Bedrock service"""
        try:
            payload = {
                "evidence": evidence
            }
            
            response = requests.post(
                f"{self.endpoint}/summarize",
                json=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                logger.error(f"Bedrock service error: {response.status_code}")
                raise Exception(f"Bedrock service error: {response.status_code}")
            
            result = response.json()
            summary = result.get('summary', 'Unable to generate summary')
            
            logger.info(f"Successfully generated summary of {len(summary)} characters")
            return summary
            
        except Exception as e:
            logger.error(f"Bedrock summarization failed: {e}")
            raise

# Initialize clients
sparql_client = SPARQLClient(NEPTUNE_ENDPOINT)
bedrock_client = BedrockClient(BEDROCK_ENDPOINT)

def build_ddi_sparql_query(drug_a: str, drug_b: str) -> str:
    """
    Build SPARQL query to find drug-drug interaction evidence
    """
    query = f"""
    SELECT ?interaction ?severity ?mechanism ?evidence ?source ?confidence
    WHERE {{
        ?interaction rdf:type ddi:DrugDrugInteraction .
        ?interaction ddi:involvesDrug ?drugA .
        ?interaction ddi:involvesDrug ?drugB .
        ?interaction ddi:severity ?severity .
        ?interaction ddi:mechanism ?mechanism .
        ?interaction ddi:evidence ?evidence .
        ?interaction ddi:source ?source .
        ?interaction ddi:confidence ?confidence .
        
        ?drugA rdfs:label "{drug_a}" .
        ?drugB rdfs:label "{drug_b}" .
        
        FILTER(?drugA != ?drugB)
    }}
    ORDER BY DESC(?confidence)
    """
    
    logger.info(f"Built SPARQL query for DDI between {drug_a} and {drug_b}")
    return query

def format_ddi_evidence(results: List[Dict[str, Any]]) -> List[str]:
    """
    Format SPARQL results into evidence strings
    """
    evidence = []
    
    for result in results:
        interaction = result.get('interaction', 'Unknown interaction')
        severity = result.get('severity', 'Unknown severity')
        mechanism = result.get('mechanism', 'Unknown mechanism')
        evidence_text = result.get('evidence', 'No evidence provided')
        source = result.get('source', 'Unknown source')
        confidence = result.get('confidence', 'Unknown confidence')
        
        evidence_item = f"Interaction: {interaction} | Severity: {severity} | Mechanism: {mechanism} | Evidence: {evidence_text} | Source: {source} | Confidence: {confidence}"
        evidence.append(evidence_item)
    
    logger.info(f"Formatted {len(evidence)} evidence items")
    return evidence

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Test Neptune connection
        test_query = "SELECT ?s WHERE { ?s ?p ?o } LIMIT 1"
        sparql_client.query(test_query)
        neptune_status = "ok"
    except Exception as e:
        logger.error(f"Neptune health check failed: {e}")
        neptune_status = "error"
    
    # Test Bedrock connection
    try:
        response = requests.get(f"{BEDROCK_ENDPOINT}/health", timeout=5)
        bedrock_status = "ok" if response.status_code == 200 else "error"
    except Exception as e:
        logger.error(f"Bedrock health check failed: {e}")
        bedrock_status = "error"
    
    return jsonify({
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "neptune": neptune_status,
            "bedrock": bedrock_status
        }
    })

@app.route('/ddi', methods=['POST'])
def analyze_ddi():
    """
    Analyze drug-drug interaction
    POST body: { "drugA": "...", "drugB": "..." }
    """
    try:
        data = request.get_json()
        
        if not data:
            logger.warning("No JSON data provided in DDI request")
            return jsonify({"error": "No JSON data provided"}), 400
        
        drug_a = data.get('drugA', '').strip()
        drug_b = data.get('drugB', '').strip()
        
        if not drug_a or not drug_b:
            logger.warning("Missing drug names in DDI request")
            return jsonify({"error": "Both drugA and drugB are required"}), 400
        
        if drug_a.lower() == drug_b.lower():
            logger.warning("Same drug specified for both drugA and drugB")
            return jsonify({"error": "drugA and drugB must be different"}), 400
        
        logger.info(f"Analyzing DDI between {drug_a} and {drug_b}")
        
        # Build and execute SPARQL query
        sparql_query = build_ddi_sparql_query(drug_a, drug_b)
        sparql_results = sparql_client.query(sparql_query)
        
        # Format evidence
        evidence = format_ddi_evidence(sparql_results)
        
        # Generate summary using Bedrock
        summary = ""
        if evidence:
            summary = bedrock_client.summarize(evidence)
        else:
            summary = f"No known interactions found between {drug_a} and {drug_b}"
        
        logger.info(f"DDI analysis completed for {drug_a} and {drug_b}")
        
        return jsonify({
            "drugA": drug_a,
            "drugB": drug_b,
            "evidence": evidence,
            "summary": summary,
            "timestamp": datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logger.error(f"DDI analysis failed: {e}")
        return jsonify({"error": "DDI analysis failed"}), 500

@app.route('/ddi', methods=['GET'])
def analyze_ddi_get():
    """
    Analyze drug-drug interaction via GET request
    GET /ddi?q=drugA,drugB
    """
    try:
        query_param = request.args.get('q', '')
        
        if not query_param:
            logger.warning("No query parameter provided in DDI GET request")
            return jsonify({"error": "Query parameter 'q' is required"}), 400
        
        # Parse drug names from query parameter
        drugs = [drug.strip() for drug in query_param.split(',')]
        
        if len(drugs) != 2:
            logger.warning(f"Invalid number of drugs in query: {len(drugs)}")
            return jsonify({"error": "Query must contain exactly 2 drugs separated by comma"}), 400
        
        drug_a, drug_b = drugs
        
        if not drug_a or not drug_b:
            logger.warning("Empty drug names in DDI GET request")
            return jsonify({"error": "Both drug names must be non-empty"}), 400
        
        if drug_a.lower() == drug_b.lower():
            logger.warning("Same drug specified for both drugs in GET request")
            return jsonify({"error": "Drug names must be different"}), 400
        
        logger.info(f"Analyzing DDI between {drug_a} and {drug_b} via GET request")
        
        # Build and execute SPARQL query
        sparql_query = build_ddi_sparql_query(drug_a, drug_b)
        sparql_results = sparql_client.query(sparql_query)
        
        # Format evidence
        evidence = format_ddi_evidence(sparql_results)
        
        # Generate summary using Bedrock
        summary = ""
        if evidence:
            summary = bedrock_client.summarize(evidence)
        else:
            summary = f"No known interactions found between {drug_a} and {drug_b}"
        
        logger.info(f"DDI analysis completed for {drug_a} and {drug_b}")
        
        return jsonify({
            "drugA": drug_a,
            "drugB": drug_b,
            "evidence": evidence,
            "summary": summary,
            "timestamp": datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logger.error(f"DDI analysis failed: {e}")
        return jsonify({"error": "DDI analysis failed"}), 500

@app.route('/drugs', methods=['GET'])
def list_drugs():
    """
    List available drugs in the knowledge base
    """
    try:
        query = """
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX drug: <http://example.org/drug#>
        
        SELECT ?drug ?label
        WHERE {
            ?drug rdf:type drug:Drug .
            ?drug rdfs:label ?label .
        }
        ORDER BY ?label
        """
        
        results = sparql_client.query(query)
        drugs = [{"id": result.get('drug', ''), "name": result.get('label', '')} for result in results]
        
        logger.info(f"Retrieved {len(drugs)} drugs from knowledge base")
        
        return jsonify({
            "drugs": drugs,
            "count": len(drugs),
            "timestamp": datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Failed to list drugs: {e}")
        return jsonify({"error": "Failed to list drugs"}), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    logger.info(f"Starting DDI API on port {FLASK_PORT}")
    app.run(host='0.0.0.0', port=FLASK_PORT, debug=True)