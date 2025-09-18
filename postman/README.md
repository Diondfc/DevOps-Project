# DDI API Postman Collection

This directory contains Postman collections and environments for testing the Drug-Drug Interaction (DDI) API.

## Files

- `ddi-collection.json` - Main DDI API collection
- `ddi-environment-local.json` - Local development environment
- `collection.json` - Original Knowledge Graph API collection (legacy)
- `environment.json` - Original environment (legacy)

## Quick Start

### 1. Import Collection and Environment

#### Method 1: Import from Files
1. Open Postman
2. Click **Import** button
3. Select both files:
   - `ddi-collection.json`
   - `ddi-environment-local.json`
4. Click **Import**

#### Method 2: Import from URL (if hosted)
1. Open Postman
2. Click **Import** button
3. Select **Link** tab
4. Enter collection URL: `https://raw.githubusercontent.com/your-repo/postman/ddi-collection.json`
5. Enter environment URL: `https://raw.githubusercontent.com/your-repo/postman/ddi-environment-local.json`
6. Click **Import**

### 2. Set Environment
1. Click the environment dropdown (top-right)
2. Select **DDI API - Local**
3. Verify variables are loaded correctly

### 3. Start Services
```bash
cd local
make up

# Load sample data
cd ../data/sample
python load_ddi_simple.py
```

### 4. Run Tests
1. Open the **DDI API Collection**
2. Click **Run** button
3. Select all requests or specific folders
4. Click **Run DDI API Collection**

## Collection Structure

### Health Check
- **GET /health** - API health check with service status

### Drug-Drug Interactions
- **POST /ddi - Aspirin + Warfarin** - Example DDI analysis
- **POST /ddi - Ibuprofen + Metformin** - Another DDI example
- **POST /ddi - Warfarin + Acetaminophen** - Third DDI example
- **GET /ddi - Aspirin + Warfarin** - GET endpoint example
- **GET /ddi - Ibuprofen + Metformin** - GET endpoint example

### Drug Management
- **GET /drugs** - List all available drugs

### Error Handling
- **DDI Analysis - Missing drugA** - Test missing parameter
- **DDI Analysis - Same drug** - Test invalid input
- **DDI Analysis - Invalid GET query** - Test malformed query

## Environment Variables

### Local Environment (`ddi-environment-local.json`)

| Variable | Value | Description |
|----------|-------|-------------|
| `base_url` | `http://localhost:8080` | DDI API base URL |
| `neptune_endpoint` | `http://localhost:8182` | Neptune Local endpoint |
| `bedrock_endpoint` | `http://localhost:8090` | Bedrock Mock endpoint |
| `drug_a` | `Aspirin` | Default first drug |
| `drug_b` | `Warfarin` | Default second drug |
| `test_drug_1` | `Ibuprofen` | Test drug 1 |
| `test_drug_2` | `Metformin` | Test drug 2 |
| `test_drug_3` | `Acetaminophen` | Test drug 3 |
| `test_drug_4` | `Digoxin` | Test drug 4 |
| `api_version` | `v1` | API version |
| `timeout` | `10000` | Request timeout (ms) |

## Request Examples

### Health Check
```http
GET http://localhost:8080/health
```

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

### DDI Analysis (POST)
```http
POST http://localhost:8080/ddi
Content-Type: application/json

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
  "summary": "Moderate interaction between Aspirin and Warfarin due to pharmacokinetic effects. Clinical monitoring recommended.",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### DDI Analysis (GET)
```http
GET http://localhost:8080/ddi?q=Aspirin,Warfarin
```

### List Drugs
```http
GET http://localhost:8080/drugs
```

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
  "count": 6,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## Test Scripts

The collection includes automated test scripts for each request:

### Health Check Tests
- Status code is 200
- Response has status field
- Response has services field

### DDI Analysis Tests
- Status code is 200
- Response has required fields (drugA, drugB, evidence, summary)
- Evidence is an array
- Summary is not empty

### Drug Listing Tests
- Status code is 200
- Response has drugs array
- Response has count field
- Drugs have required fields (id, name)

### Error Handling Tests
- Status code is 400 for invalid requests
- Response has error field

## Running Tests

### Run All Tests
1. Select **DDI API Collection**
2. Click **Run** button
3. Select all requests
4. Click **Run DDI API Collection**

### Run Specific Folder
1. Select a folder (e.g., "Drug-Drug Interactions")
2. Click **Run** button
3. Select requests in that folder
4. Click **Run**

### Run Individual Request
1. Select a specific request
2. Click **Send** button
3. View results in the response panel

## Customization

### Adding New Requests
1. Right-click on a folder
2. Select **Add Request**
3. Configure the request:
   - Method (GET, POST, etc.)
   - URL with variables
   - Headers
   - Body (for POST requests)
4. Add test scripts if needed

### Modifying Environment Variables
1. Click the environment dropdown
2. Select **DDI API - Local**
3. Click the **Edit** button (pencil icon)
4. Modify variables as needed
5. Click **Save**

### Creating New Environments
1. Click the environment dropdown
2. Click **Manage Environments**
3. Click **Add**
4. Configure environment variables
5. Click **Add**

## Troubleshooting

### Common Issues

#### 1. Connection Refused
**Error:** `Error: connect ECONNREFUSED 127.0.0.1:8080`

**Solution:**
- Ensure services are running: `cd local && make up`
- Check if port 8080 is available
- Verify environment variables

#### 2. Timeout Errors
**Error:** `Error: timeout of 10000ms exceeded`

**Solution:**
- Increase timeout in environment variables
- Check if services are responding slowly
- Verify network connectivity

#### 3. 404 Not Found
**Error:** `404 Not Found`

**Solution:**
- Check if the API is running on the correct port
- Verify the base_url environment variable
- Ensure the endpoint path is correct

#### 4. 500 Internal Server Error
**Error:** `500 Internal Server Error`

**Solution:**
- Check API logs: `cd local && make logs`
- Verify Neptune and Bedrock services are running
- Check if sample data is loaded

### Debug Steps

1. **Check Service Status:**
   ```bash
   cd local
   make health
   ```

2. **Check API Health:**
   ```bash
   curl http://localhost:8080/health
   ```

3. **Check Neptune:**
   ```bash
   curl -X POST http://localhost:8182/sparql \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "query=SELECT ?s WHERE { ?s ?p ?o } LIMIT 1"
   ```

4. **Check Bedrock Mock:**
   ```bash
   curl http://localhost:8090/health
   ```

5. **Reload Sample Data:**
   ```bash
   cd data/sample
   python load_ddi_simple.py
   ```

## Advanced Usage

### Pre-request Scripts
Add scripts that run before each request:

```javascript
// Set timestamp
pm.environment.set("timestamp", new Date().toISOString());

// Generate random drug combination
const drugs = ["Aspirin", "Warfarin", "Ibuprofen", "Metformin"];
const drugA = drugs[Math.floor(Math.random() * drugs.length)];
const drugB = drugs[Math.floor(Math.random() * drugs.length)];
pm.environment.set("drug_a", drugA);
pm.environment.set("drug_b", drugB);
```

### Test Scripts
Add custom test scripts:

```javascript
// Custom test for DDI analysis
pm.test("DDI analysis completed successfully", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.evidence.length).to.be.greaterThan(0);
    pm.expect(jsonData.summary).to.include("interaction");
});

// Save response data for next request
pm.test("Save drug data", function () {
    var jsonData = pm.response.json();
    pm.environment.set("last_drug_a", jsonData.drugA);
    pm.environment.set("last_drug_b", jsonData.drugB);
});
```

### Collection Runner
Use the Collection Runner for automated testing:

1. Click **Runner** button
2. Select **DDI API Collection**
3. Select **DDI API - Local** environment
4. Configure iterations and delay
5. Click **Run DDI API Collection**

## Export and Sharing

### Export Collection
1. Right-click on **DDI API Collection**
2. Select **Export**
3. Choose format (Collection v2.1)
4. Save the file

### Export Environment
1. Click environment dropdown
2. Click **Manage Environments**
3. Select **DDI API - Local**
4. Click **Export**
5. Save the file

### Share with Team
1. Export both collection and environment
2. Share files via version control
3. Team members import the files
4. Set up their own environments if needed

## Best Practices

1. **Use Environment Variables:** Always use variables for URLs and common values
2. **Add Test Scripts:** Include assertions for response validation
3. **Organize Requests:** Group related requests in folders
4. **Document Requests:** Add descriptions and examples
5. **Version Control:** Keep collections in version control
6. **Regular Testing:** Run tests regularly during development
7. **Error Handling:** Test both success and error scenarios