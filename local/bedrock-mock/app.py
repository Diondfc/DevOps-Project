"""
Bedrock Mock Service
Lightweight HTTP service for deterministic drug interaction summarization
"""

import json
import logging
import hashlib
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BedrockMockHandler(BaseHTTPRequestHandler):
    """HTTP request handler for Bedrock mock service"""
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/health':
            self._handle_health()
        elif parsed_path.path == '/status':
            self._handle_status()
        else:
            self._send_error(404, "Not Found")
    
    def do_POST(self):
        """Handle POST requests"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/summarize':
            self._handle_summarize()
        else:
            self._send_error(404, "Not Found")
    
    def _handle_health(self):
        """Handle health check requests"""
        response = {
            "status": "healthy",
            "service": "bedrock-mock",
            "version": "1.0.0"
        }
        self._send_json_response(200, response)
    
    def _handle_status(self):
        """Handle status requests"""
        response = {
            "status": "running",
            "service": "bedrock-mock",
            "endpoints": ["/health", "/status", "/summarize"]
        }
        self._send_json_response(200, response)
    
    def _handle_summarize(self):
        """Handle summarization requests"""
        try:
            # Read request body
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self._send_error(400, "No content provided")
                return
            
            body = self.rfile.read(content_length)
            data = json.loads(body.decode('utf-8'))
            
            # Extract evidence
            evidence = data.get('evidence', [])
            if not evidence:
                self._send_error(400, "No evidence provided")
                return
            
            # Generate deterministic summary
            summary = self._generate_deterministic_summary(evidence)
            
            response = {
                "summary": summary,
                "evidence_count": len(evidence),
                "service": "bedrock-mock"
            }
            
            self._send_json_response(200, response)
            
        except json.JSONDecodeError:
            self._send_error(400, "Invalid JSON")
        except Exception as e:
            logger.error(f"Summarization error: {e}")
            self._send_error(500, "Internal server error")
    
    def _generate_deterministic_summary(self, evidence):
        """
        Generate a deterministic summary based on evidence
        This ensures consistent results for testing
        """
        if not evidence:
            return "No evidence provided for summarization."
        
        # Create a hash of the evidence for deterministic behavior
        evidence_text = " ".join(evidence)
        evidence_hash = hashlib.md5(evidence_text.encode()).hexdigest()
        
        # Extract key information from evidence
        severities = self._extract_severities(evidence)
        mechanisms = self._extract_mechanisms(evidence)
        interactions = self._extract_interactions(evidence)
        
        # Generate deterministic summary based on content
        summary_parts = []
        
        if interactions:
            summary_parts.append(f"Found {len(interactions)} drug interaction(s)")
        
        if severities:
            severity_counts = {}
            for severity in severities:
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            severity_summary = ", ".join([f"{count} {severity}" for severity, count in severity_counts.items()])
            summary_parts.append(f"Severity levels: {severity_summary}")
        
        if mechanisms:
            mechanism_summary = ", ".join(set(mechanisms))
            summary_parts.append(f"Mechanisms: {mechanism_summary}")
        
        # Add deterministic note based on hash
        hash_note = self._get_hash_note(evidence_hash)
        if hash_note:
            summary_parts.append(hash_note)
        
        if not summary_parts:
            summary_parts.append("Evidence analysis completed")
        
        return ". ".join(summary_parts) + "."
    
    def _extract_severities(self, evidence):
        """Extract severity levels from evidence"""
        severities = []
        for item in evidence:
            # Look for severity patterns
            severity_match = re.search(r'Severity:\s*([^|]+)', item, re.IGNORECASE)
            if severity_match:
                severities.append(severity_match.group(1).strip())
        return severities
    
    def _extract_mechanisms(self, evidence):
        """Extract mechanisms from evidence"""
        mechanisms = []
        for item in evidence:
            # Look for mechanism patterns
            mechanism_match = re.search(r'Mechanism:\s*([^|]+)', item, re.IGNORECASE)
            if mechanism_match:
                mechanisms.append(mechanism_match.group(1).strip())
        return mechanisms
    
    def _extract_interactions(self, evidence):
        """Extract interaction information from evidence"""
        interactions = []
        for item in evidence:
            # Look for interaction patterns
            if 'interaction' in item.lower():
                interactions.append(item)
        return interactions
    
    def _get_hash_note(self, evidence_hash):
        """Get a deterministic note based on evidence hash"""
        # Use hash to determine additional context
        hash_int = int(evidence_hash[:8], 16)
        
        if hash_int % 3 == 0:
            return "Clinical monitoring recommended"
        elif hash_int % 3 == 1:
            return "Consider alternative medications"
        else:
            return "Dosage adjustment may be required"
    
    def _send_json_response(self, status_code, data):
        """Send JSON response"""
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        
        response_json = json.dumps(data, indent=2)
        self.wfile.write(response_json.encode('utf-8'))
    
    def _send_error(self, status_code, message):
        """Send error response"""
        error_data = {
            "error": message,
            "status_code": status_code,
            "service": "bedrock-mock"
        }
        self._send_json_response(status_code, error_data)
    
    def log_message(self, format, *args):
        """Override to use our logger"""
        logger.info(f"{self.address_string()} - {format % args}")

def run_server(port=8090):
    """Run the HTTP server"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, BedrockMockHandler)
    
    logger.info(f"Bedrock Mock service starting on port {port}")
    logger.info(f"Available endpoints:")
    logger.info(f"  GET  /health - Health check")
    logger.info(f"  GET  /status - Service status")
    logger.info(f"  POST /summarize - Summarize evidence")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        httpd.shutdown()

if __name__ == '__main__':
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8090
    run_server(port)