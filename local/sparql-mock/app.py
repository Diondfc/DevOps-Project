#!/usr/bin/env python3
"""
Mock SPARQL endpoint for local development
Simulates Neptune Local behavior for DDI API testing
"""

import json
import logging
import re
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import sys

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MockSPARQLHandler(BaseHTTPRequestHandler):
    """HTTP handler for mock SPARQL endpoint"""
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_url = urlparse(self.path)
        
        if parsed_url.path == '/health' or parsed_url.path == '/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {"status": "ok", "service": "sparql-mock"}
            self.wfile.write(json.dumps(response).encode())
            return
        
        if parsed_url.path == '/sparql':
            # Handle SPARQL query via GET
            query_params = parse_qs(parsed_url.query)
            query = query_params.get('query', [None])[0]
            
            if query:
                # URL decode the query
                from urllib.parse import unquote
                query = unquote(query)
                response = self.process_sparql_query(query)
                self.send_response(200)
                self.send_header('Content-type', 'application/sparql-results+json')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())
            else:
                self.send_error(400, "Missing query parameter")
            return
        
        # Default response
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b'Mock SPARQL Endpoint - Ready for queries')
    
    def do_POST(self):
        """Handle POST requests"""
        parsed_url = urlparse(self.path)
        
        if parsed_url.path == '/sparql':
            # Handle SPARQL query via POST
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            
            # Parse form data
            if self.headers.get('Content-Type', '').startswith('application/x-www-form-urlencoded'):
                query_params = parse_qs(post_data.decode())
                query = query_params.get('query', [None])[0]
            else:
                # Try to parse as JSON
                try:
                    data = json.loads(post_data.decode())
                    query = data.get('query')
                except:
                    query = None
            
            if query:
                response = self.process_sparql_query(query)
                self.send_response(200)
                self.send_header('Content-type', 'application/sparql-results+json')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())
            else:
                self.send_error(400, "Missing query parameter")
            return
        
        # Default response
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b'Mock SPARQL Endpoint - Ready for queries')
    
    def process_sparql_query(self, query):
        """Process SPARQL query and return mock results"""
        logger.info(f"Processing SPARQL query: {query[:100]}...")
        logger.info(f"Full query: {query}")
        
        # Mock drug data
        mock_drugs = [
            {
                "id": "http://example.org/drug/aspirin",
                "name": "Aspirin",
                "type": "Drug"
            },
            {
                "id": "http://example.org/drug/warfarin", 
                "name": "Warfarin",
                "type": "Drug"
            },
            {
                "id": "http://example.org/drug/ibuprofen",
                "name": "Ibuprofen", 
                "type": "Drug"
            },
            {
                "id": "http://example.org/drug/acetaminophen",
                "name": "Acetaminophen",
                "type": "Drug"
            },
            {
                "id": "http://example.org/drug/metformin",
                "name": "Metformin",
                "type": "Drug"
            },
            {
                "id": "http://example.org/drug/digoxin",
                "name": "Digoxin",
                "type": "Drug"
            }
        ]
        
        # Mock interaction data
        mock_interactions = [
            {
                "id": "http://example.org/interaction/1",
                "drugA": "Aspirin",
                "drugB": "Warfarin",
                "severity": "Moderate",
                "mechanism": "Pharmacokinetic",
                "evidence": "Aspirin may increase the anticoagulant effect of warfarin",
                "source": "Clinical Pharmacology",
                "confidence": 0.85
            },
            {
                "id": "http://example.org/interaction/2",
                "drugA": "Ibuprofen",
                "drugB": "Metformin",
                "severity": "Minor",
                "mechanism": "Pharmacodynamic",
                "evidence": "Ibuprofen may slightly increase the risk of lactic acidosis with metformin",
                "source": "Drug Interactions Database",
                "confidence": 0.72
            },
            {
                "id": "http://example.org/interaction/3",
                "drugA": "Warfarin",
                "drugB": "Acetaminophen",
                "severity": "Major",
                "mechanism": "Pharmacokinetic",
                "evidence": "Acetaminophen may increase the anticoagulant effect of warfarin",
                "source": "Clinical Studies",
                "confidence": 0.91
            }
        ]
        
        # Parse query to determine response
        query_lower = query.lower()
        
        if 'select' in query_lower and 'drug' in query_lower:
            # Return drug list
            return {
                "head": {
                    "vars": ["id", "name", "type"]
                },
                "results": {
                    "bindings": [
                        {
                            "id": {"value": drug["id"], "type": "uri"},
                            "name": {"value": drug["name"], "type": "literal"},
                            "type": {"value": drug["type"], "type": "literal"}
                        }
                        for drug in mock_drugs
                    ]
                }
            }
        
        elif 'select' in query_lower and ('interaction' in query_lower or 'severity' in query_lower or 'mechanism' in query_lower):
            # Return interaction data - check if query mentions specific drugs
            filtered_interactions = []
            if 'aspirin' in query_lower and 'warfarin' in query_lower:
                filtered_interactions = [mock_interactions[0]]  # Aspirin + Warfarin
            elif 'ibuprofen' in query_lower and 'metformin' in query_lower:
                filtered_interactions = [mock_interactions[1]]  # Ibuprofen + Metformin
            elif 'warfarin' in query_lower and 'acetaminophen' in query_lower:
                filtered_interactions = [mock_interactions[2]]  # Warfarin + Acetaminophen
            else:
                # Default to Aspirin + Warfarin for any DDI query
                filtered_interactions = [mock_interactions[0]]
            
            return {
                "head": {
                    "vars": ["interaction", "severity", "mechanism", "evidence", "source", "confidence"]
                },
                "results": {
                    "bindings": [
                        {
                            "interaction": {"value": interaction["id"], "type": "uri"},
                            "severity": {"value": interaction["severity"], "type": "literal"},
                            "mechanism": {"value": interaction["mechanism"], "type": "literal"},
                            "evidence": {"value": interaction["evidence"], "type": "literal"},
                            "source": {"value": interaction["source"], "type": "literal"},
                            "confidence": {"value": str(interaction["confidence"]), "type": "literal"}
                        }
                        for interaction in filtered_interactions
                    ]
                }
            }
        
        elif 'ask' in query_lower:
            # Return boolean result
            return {
                "head": {},
                "boolean": True
            }
        
        elif 'construct' in query_lower or 'describe' in query_lower:
            # Return RDF data
            return {
                "head": {},
                "results": {
                    "bindings": []
                }
            }
        
        else:
            # Default response
            return {
                "head": {
                    "vars": ["result"]
                },
                "results": {
                    "bindings": [
                        {
                            "result": {"value": "Mock SPARQL response", "type": "literal"}
                        }
                    ]
                }
            }
    
    def log_message(self, format, *args):
        """Override to use our logger"""
        logger.info(f"{self.address_string()} - {format % args}")

def run_server(port=8182):
    """Run the mock SPARQL server"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, MockSPARQLHandler)
    
    logger.info(f"Mock SPARQL endpoint starting on port {port}")
    logger.info(f"Health check: http://localhost:{port}/health")
    logger.info(f"SPARQL endpoint: http://localhost:{port}/sparql")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Shutting down mock SPARQL endpoint")
        httpd.shutdown()

if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8182
    run_server(port)
