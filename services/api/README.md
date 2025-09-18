# Drug-Drug Interaction (DDI) API

A Flask-based API for analyzing drug-drug interactions using SPARQL queries against Neptune and AI-powered summarization via Bedrock.

## Features

- **Health Check**: Monitor API and service status
- **DDI Analysis**: Analyze drug-drug interactions via POST and GET endpoints
- **SPARQL Integration**: Query Neptune graph database for interaction evidence
- **AI Summarization**: Generate concise summaries using Bedrock
- **Drug Listing**: List available drugs in the knowledge base
- **Robust Logging**: Comprehensive logging with configurable levels
- **Environment Configuration**: No hardcoded secrets, uses .env files
- **Unit Tests**: Comprehensive test suite with mocking

## API Endpoints

### Health Check
```
GET /health
```
Returns API status and service health information.

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2024-01-01T00:00:00Z",
  "services": {
    "neptune": "ok",
    "bedrock": "ok"
  }
}
```

### Drug-Drug Interaction Analysis

#### POST /ddi
Analyze drug interactions via POST request.

**Request Body:**
```json
{
  "drugA": "Aspirin",
  "drugB": "Warfarin"
}
```

**Response:**
```json
{
  "drugA": "Aspirin",
  "drugB": "Warfarin",
  "evidence": [
    "Interaction: http://example.org/interaction/1 | Severity: Moderate | Mechanism: Pharmacokinetic | Evidence: Aspirin may increase the anticoagulant effect of warfarin | Source: Clinical Pharmacology | Confidence: 0.85"
  ],
  "summary": "Moderate interaction between Aspirin and Warfarin due to pharmacokinetic effects...",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

#### GET /ddi?q=drugA,drugB
Convenience endpoint for drug interaction analysis.

**Example:**
```
GET /ddi?q=Aspirin,Warfarin
```

### Drug Listing
```
GET /drugs
```
List all available drugs in the knowledge base.

**Response:**
```json
{
  "drugs": [
    {
      "id": "http://example.org/drug/aspirin",
      "name": "Aspirin"
    },
    {
      "id": "http://example.org/drug/warfarin",
      "name": "Warfarin"
    }
  ],
  "count": 2,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## Configuration

### Environment Variables

Copy `env.example` to `.env` and configure:

```env
# Neptune configuration
NEPTUNE_ENDPOINT=http://neptune-local:8182

# Bedrock configuration
BEDROCK_ENDPOINT=http://bedrock-mock:8090

# AWS configuration
AWS_REGION=us-east-1

# Flask configuration
FLASK_PORT=8080
FLASK_ENV=development
FLASK_DEBUG=True

# Logging configuration
LOG_LEVEL=INFO
```

### SPARQL Query Structure

The API builds SPARQL queries to find drug-drug interactions:

```sparql
PREFIX ddi: <http://example.org/ddi#>
PREFIX drug: <http://example.org/drug#>

SELECT ?interaction ?severity ?mechanism ?evidence ?source ?confidence
WHERE {
    ?interaction rdf:type ddi:DrugDrugInteraction .
    ?interaction ddi:involvesDrug ?drugA .
    ?interaction ddi:involvesDrug ?drugB .
    ?interaction ddi:severity ?severity .
    ?interaction ddi:mechanism ?mechanism .
    ?interaction ddi:evidence ?evidence .
    ?interaction ddi:source ?source .
    ?interaction ddi:confidence ?confidence .
    
    ?drugA rdfs:label "Aspirin" .
    ?drugB rdfs:label "Warfarin" .
    
    FILTER(?drugA != ?drugB)
}
ORDER BY DESC(?confidence)
```

## Development

### Local Development

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment:**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Run tests:**
   ```bash
   pytest
   ```

### Docker Development

1. **Build the image:**
   ```bash
   docker build -t ddi-api .
   ```

2. **Run the container:**
   ```bash
   docker run -p 8080:8080 --env-file .env ddi-api
   ```

### Testing

#### Unit Tests
```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_ddi_api.py

# Run with coverage
pytest --cov=app
```

#### Integration Testing
```bash
# Start the API
python app.py

# Run test client
python test_client.py
```

## Architecture

### Components

- **Flask App**: Main API application
- **SPARQLClient**: Handles Neptune SPARQL queries
- **BedrockClient**: Manages AI summarization requests
- **Logging**: Structured logging with configurable levels
- **Error Handling**: Comprehensive error handling and responses

### Data Flow

1. **Request**: Client sends drug names via POST/GET
2. **Validation**: API validates input parameters
3. **SPARQL Query**: Builds and executes SPARQL query against Neptune
4. **Evidence Processing**: Formats SPARQL results into evidence strings
5. **AI Summarization**: Sends evidence to Bedrock for summarization
6. **Response**: Returns structured JSON with evidence and summary

### Error Handling

- **400 Bad Request**: Invalid input parameters
- **500 Internal Server Error**: SPARQL or Bedrock service errors
- **404 Not Found**: Invalid endpoints

## Logging

The API uses structured logging with the following levels:

- **INFO**: General application flow
- **WARNING**: Non-critical issues
- **ERROR**: Service errors and exceptions
- **DEBUG**: Detailed debugging information

Log format:
```
2024-01-01 12:00:00,000 - app - INFO - DDI analysis completed for Aspirin and Warfarin
```

## Performance

### Optimization

- **Connection Pooling**: Reuses SPARQL connections
- **Timeout Handling**: Configurable timeouts for external services
- **Error Recovery**: Graceful handling of service failures
- **Logging Efficiency**: Async logging to prevent blocking

### Monitoring

- **Health Checks**: Regular service health monitoring
- **Request Logging**: Track API usage and performance
- **Error Tracking**: Monitor and alert on service errors

## Security

### Best Practices

- **No Hardcoded Secrets**: All configuration via environment variables
- **Input Validation**: Strict validation of all input parameters
- **Error Sanitization**: Safe error messages without sensitive information
- **CORS Support**: Configurable cross-origin resource sharing

## Deployment

### Production Considerations

- **Gunicorn**: Production WSGI server with multiple workers
- **Health Checks**: Container health monitoring
- **Logging**: Structured logging for production monitoring
- **Environment**: Proper environment variable configuration

### Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8080
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "4", "app:app"]
```

## Troubleshooting

### Common Issues

1. **Neptune Connection**: Verify NEPTUNE_ENDPOINT configuration
2. **Bedrock Service**: Check BEDROCK_ENDPOINT and service availability
3. **SPARQL Errors**: Validate SPARQL query syntax and data format
4. **Logging**: Check LOG_LEVEL configuration for appropriate verbosity

### Debug Mode

Enable debug mode for detailed error information:

```env
FLASK_DEBUG=True
LOG_LEVEL=DEBUG
```
