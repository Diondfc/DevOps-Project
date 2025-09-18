# Bedrock Mock Service

A lightweight HTTP service that simulates Amazon Bedrock summarization functionality for local development and testing.

## Features

- **Deterministic Summarization**: Same evidence always produces the same summary
- **Lightweight**: Uses only Python standard library (no external dependencies)
- **Fast**: Minimal overhead for local development
- **Testable**: Designed for reliable unit and integration testing

## Endpoints

### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "bedrock-mock",
  "version": "1.0.0"
}
```

### GET /status
Service status and available endpoints.

**Response:**
```json
{
  "status": "running",
  "service": "bedrock-mock",
  "endpoints": ["/health", "/status", "/summarize"]
}
```

### POST /summarize
Summarize evidence array.

**Request:**
```json
{
  "evidence": [
    "Interaction: http://example.org/interaction/1 | Severity: Moderate | Mechanism: Pharmacokinetic | Evidence: Aspirin may increase the anticoagulant effect of warfarin | Source: Clinical Pharmacology | Confidence: 0.85",
    "Interaction: http://example.org/interaction/2 | Severity: Severe | Mechanism: Pharmacodynamic | Evidence: Enhanced therapeutic effect | Source: Case report | Confidence: 0.92"
  ]
}
```

**Response:**
```json
{
  "summary": "Found 2 drug interaction(s). Severity levels: 1 Moderate, 1 Severe. Mechanisms: Pharmacokinetic, Pharmacodynamic. Clinical monitoring recommended.",
  "evidence_count": 2,
  "service": "bedrock-mock"
}
```

## Deterministic Behavior

The service is designed to be deterministic for testing:

1. **Same Evidence → Same Summary**: Identical evidence always produces identical summaries
2. **Different Evidence → Different Summary**: Different evidence produces different summaries
3. **Hash-Based Logic**: Uses MD5 hash of evidence for consistent additional context
4. **Pattern Extraction**: Extracts severity, mechanism, and interaction patterns from evidence

## Local Development

### Run with Python
```bash
cd local/bedrock-mock
python app.py 8090
```

### Run with Docker
```bash
cd local/bedrock-mock
docker build -t bedrock-mock .
docker run -p 8090:8090 bedrock-mock
```

### Test Deterministic Behavior
```bash
python test_deterministic.py
```

## Docker

### Build
```bash
docker build -t bedrock-mock .
```

### Run
```bash
docker run -p 8090:8090 bedrock-mock
```

### Health Check
```bash
curl http://localhost:8090/health
```

## Testing

### Manual Testing
```bash
# Health check
curl http://localhost:8090/health

# Summarize evidence
curl -X POST http://localhost:8090/summarize \
  -H "Content-Type: application/json" \
  -d '{"evidence": ["Test evidence 1", "Test evidence 2"]}'
```

### Automated Testing
```bash
python test_deterministic.py
```

## Implementation Details

### Lightweight Design
- Uses Python's built-in `http.server` module
- No external dependencies
- Minimal memory footprint
- Fast startup time

### Deterministic Algorithm
1. **Hash Generation**: Creates MD5 hash of evidence text
2. **Pattern Extraction**: Extracts severity, mechanism, and interaction patterns
3. **Summary Generation**: Builds summary based on extracted patterns
4. **Hash-Based Context**: Adds deterministic context based on evidence hash

### Error Handling
- JSON validation
- Input validation
- Graceful error responses
- Comprehensive logging

## Integration

### With DDI API
The service is designed to work seamlessly with the DDI API:

```python
# DDI API calls Bedrock mock
response = requests.post(
    "http://bedrock-mock:8090/summarize",
    json={"evidence": evidence_list}
)
summary = response.json()["summary"]
```

### With Docker Compose
```yaml
bedrock-mock:
  build: ./bedrock-mock
  ports:
    - "8090:8090"
  networks:
    - knowledge-graph-network
```

## Performance

- **Startup Time**: < 1 second
- **Memory Usage**: < 10MB
- **Response Time**: < 10ms for typical requests
- **Concurrent Requests**: Handles multiple requests efficiently

## Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Check port usage
   netstat -tulpn | grep :8090
   
   # Kill process using port
   sudo lsof -ti:8090 | xargs kill -9
   ```

2. **Docker Build Issues**
   ```bash
   # Clean build
   docker build --no-cache -t bedrock-mock .
   ```

3. **Health Check Failures**
   ```bash
   # Check service logs
   docker logs <container_id>
   
   # Test manually
   curl -v http://localhost:8090/health
   ```

### Debug Mode
Set environment variable for verbose logging:
```bash
export PYTHONUNBUFFERED=1
python app.py 8090
```
