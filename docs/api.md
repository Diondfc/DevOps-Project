# API Documentation

## Overview

The Knowledge Graph API provides RESTful endpoints for managing and querying knowledge graphs. The API supports graph operations, data ingestion, and AI-powered summarization.

## Base URL

- **Local Development**: `http://localhost:5000`
- **Staging**: `https://api-staging.yourdomain.com`
- **Production**: `https://api.yourdomain.com`

## Authentication

Currently, the API does not require authentication for local development. For production deployments, authentication should be implemented using:

- API Keys
- JWT Tokens
- OAuth 2.0
- AWS IAM

## Content Types

- **Request**: `application/json`
- **Response**: `application/json`

## Error Handling

All errors follow a consistent format:

```json
{
  "error": "Error message",
  "code": "ERROR_CODE",
  "details": "Additional error details"
}
```

### HTTP Status Codes

- `200` - Success
- `400` - Bad Request
- `404` - Not Found
- `500` - Internal Server Error

## Endpoints

### Health Check

#### GET /health

Check the health status of the API and its dependencies.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "services": {
    "neptune": "healthy",
    "s3": "healthy",
    "bedrock": "healthy"
  }
}
```

### Entities

#### GET /entities

List all entities in the knowledge graph.

**Response:**
```json
{
  "entities": [
    {
      "id": "john",
      "label": "Person",
      "properties": {
        "name": "John Doe",
        "age": 35,
        "email": "john.doe@example.com"
      }
    }
  ],
  "count": 1
}
```

#### GET /entities/{id}

Get a specific entity by ID.

**Parameters:**
- `id` (string): Entity ID

**Response:**
```json
{
  "entity": {
    "id": "john",
    "label": "Person",
    "properties": {
      "name": "John Doe",
      "age": 35,
      "email": "john.doe@example.com"
    }
  }
}
```

### Graph Queries

#### POST /query

Execute Gremlin queries on the knowledge graph.

**Request Body:**
```json
{
  "query": "g.V().hasLabel('Person')"
}
```

**Response:**
```json
{
  "results": [
    {
      "id": "john",
      "label": "Person",
      "properties": {
        "name": "John Doe"
      }
    }
  ],
  "count": 1
}
```

#### GET /graph/stats

Get statistics about the knowledge graph.

**Response:**
```json
{
  "vertices": 10,
  "edges": 15,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Data Ingestion

#### POST /ingest

Ingest RDF/Turtle data into the knowledge graph.

**Request Body:**
```json
{
  "file_key": "sample.rdf"
}
```

**Response:**
```json
{
  "message": "Data ingested successfully",
  "file_key": "sample.rdf",
  "entities_loaded": 10
}
```

### AI Summarization

#### POST /summarize

Summarize text using Bedrock AI.

**Request Body:**
```json
{
  "text": "This is a long text that needs to be summarized...",
  "max_length": 100
}
```

**Response:**
```json
{
  "original_text": "This is a long text that needs to be summarized...",
  "summary": "This text discusses...",
  "max_length": 100
}
```

## Gremlin Query Examples

### Basic Queries

```gremlin
# Get all vertices
g.V()

# Get all edges
g.E()

# Get vertices with specific label
g.V().hasLabel('Person')

# Get vertices with specific property
g.V().has('name', 'John Doe')
```

### Advanced Queries

```gremlin
# Find people who work for ACME
g.V().hasLabel('Person').has('worksFor', 'acme-corp')

# Find projects managed by John
g.V().hasLabel('Project').has('manager', 'john')

# Get all relationships
g.V().outE()

# Find people who know each other
g.V().hasLabel('Person').out('knows')

# Get shortest path between two entities
g.V('john').repeat(out()).until(hasId('jane')).path()
```

### Aggregation Queries

```gremlin
# Count vertices by label
g.V().groupCount().by(label)

# Get average age of people
g.V().hasLabel('Person').values('age').mean()

# Find most connected entities
g.V().groupCount().by(outE().count())
```

## Rate Limiting

The API implements rate limiting to prevent abuse:

- **Requests per minute**: 1000
- **Burst limit**: 100
- **Headers**: `X-RateLimit-Limit`, `X-RateLimit-Remaining`

## Pagination

For large result sets, use pagination:

```json
{
  "query": "g.V().hasLabel('Person')",
  "limit": 10,
  "offset": 0
}
```

## Filtering

Filter results using Gremlin predicates:

```gremlin
# Filter by property value
g.V().has('age', gt(30))

# Filter by multiple conditions
g.V().has('age', gt(30)).has('worksFor', 'acme-corp')

# Filter by label and property
g.V().hasLabel('Person').has('name', containing('John'))
```

## Sorting

Sort results using Gremlin order steps:

```gremlin
# Sort by property value
g.V().hasLabel('Person').order().by('age')

# Sort in descending order
g.V().hasLabel('Person').order().by('age', desc)

# Sort by multiple properties
g.V().hasLabel('Person').order().by('age').by('name')
```

## Error Codes

| Code | Description |
|------|-------------|
| `INVALID_QUERY` | Invalid Gremlin query syntax |
| `ENTITY_NOT_FOUND` | Entity with specified ID not found |
| `FILE_NOT_FOUND` | S3 file not found |
| `NEPTUNE_ERROR` | Neptune database error |
| `BEDROCK_ERROR` | Bedrock AI service error |
| `VALIDATION_ERROR` | Request validation failed |

## SDK Examples

### Python

```python
import requests

# Health check
response = requests.get('http://localhost:5000/health')
print(response.json())

# Execute query
query = {"query": "g.V().hasLabel('Person')"}
response = requests.post('http://localhost:5000/query', json=query)
print(response.json())

# Summarize text
summary = {
    "text": "This is a long text...",
    "max_length": 50
}
response = requests.post('http://localhost:5000/summarize', json=summary)
print(response.json())
```

### JavaScript

```javascript
// Health check
fetch('http://localhost:5000/health')
  .then(response => response.json())
  .then(data => console.log(data));

// Execute query
const query = { query: "g.V().hasLabel('Person')" };
fetch('http://localhost:5000/query', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(query)
})
.then(response => response.json())
.then(data => console.log(data));
```

### cURL

```bash
# Health check
curl -X GET http://localhost:5000/health

# Execute query
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "g.V().hasLabel(\"Person\")"}'

# Summarize text
curl -X POST http://localhost:5000/summarize \
  -H "Content-Type: application/json" \
  -d '{"text": "This is a long text...", "max_length": 50}'
```
