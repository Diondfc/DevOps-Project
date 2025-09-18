# DDI Sample Data

This directory contains sample drug-drug interaction (DDI) data and loaders for local development and testing.

## Files

- `ddi.ttl` - RDF/Turtle file with drug interaction data
- `load_ddi.py` - Advanced loader with RDF parsing
- `load_ddi_simple.py` - Simple loader using direct SPARQL INSERT
- `ddi_sample.rdf` - Alternative RDF format (from previous version)

## Sample Data

### Drugs Included
- **Aspirin** - NSAID, COX inhibitor
- **Warfarin** - Anticoagulant, vitamin K antagonist  
- **Ibuprofen** - NSAID, COX inhibitor
- **Acetaminophen** - Analgesic, COX-3 inhibitor
- **Metformin** - Antidiabetic, AMPK activator
- **Digoxin** - Cardiac glycoside, Na+/K+ ATPase inhibitor

### Drug Interactions
1. **Aspirin + Warfarin** - Moderate severity, Pharmacokinetic mechanism
2. **Aspirin + Ibuprofen** - Mild severity, Pharmacodynamic mechanism
3. **Warfarin + Acetaminophen** - Moderate severity, Pharmacokinetic mechanism
4. **Ibuprofen + Metformin** - Mild severity, Pharmacokinetic mechanism
5. **Warfarin + Digoxin** - Mild severity, Pharmacokinetic mechanism
6. **Aspirin + Metformin** - Mild severity, Pharmacodynamic mechanism

### Provenance Data
- **Researchers**: Dr. John Smith, Dr. Sarah Jones, Dr. Michael Brown, etc.
- **Institutions**: Pharmaceutical Research Institute, Clinical Pharmacology Center, etc.
- **Data Sources**: Clinical Pharmacology Database, Drug Interactions Database, etc.
- **Study Dates**: 2022-2023 timeframe
- **Confidence Scores**: 0.55-0.85 range

## Quick Start

### 1. Start Services
```bash
cd local
make up
```

### 2. Load DDI Data
```bash
cd data/sample
python load_ddi_simple.py
```

### 3. Test DDI API
```bash
# Health check
curl http://localhost:8080/health

# List drugs
curl http://localhost:8080/drugs

# Analyze drug interaction
curl -X POST http://localhost:8080/ddi \
  -H "Content-Type: application/json" \
  -d '{"drugA": "Aspirin", "drugB": "Warfarin"}'

# Analyze via GET
curl "http://localhost:8080/ddi?q=Aspirin,Warfarin"
```

## Data Loading

### Simple Loader (Recommended)
```bash
python load_ddi_simple.py
```

**Features:**
- Direct SPARQL INSERT
- No external dependencies
- Fast loading
- Built-in verification

### Advanced Loader
```bash
python load_ddi.py
```

**Features:**
- RDF parsing with rdflib
- Individual statement processing
- Detailed error handling
- Progress tracking

### Manual Loading
```bash
# Using curl
curl -X POST http://localhost:8182/sparql \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "update=INSERT DATA { <your-turtle-content> }"
```

## Data Structure

### RDF Namespaces
```turtle
@prefix ddi: <http://example.org/ddi#> .
@prefix drug: <http://example.org/drug#> .
@prefix interaction: <http://example.org/interaction#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
```

### Drug Properties
- `rdfs:label` - Drug name
- `drug:genericName` - Generic name
- `drug:brandNames` - Brand names
- `drug:class` - Drug class
- `drug:mechanism` - Mechanism of action
- `drug:indication` - Indications

### Interaction Properties
- `ddi:involvesDrug` - Related drugs
- `ddi:severity` - Interaction severity
- `ddi:mechanism` - Interaction mechanism
- `ddi:evidence` - Clinical evidence
- `ddi:clinicalSignificance` - Clinical recommendations
- `ddi:confidence` - Confidence score
- `ddi:onset` - Onset timing
- `ddi:reversibility` - Reversibility

### Provenance Properties
- `prov:wasGeneratedBy` - Study activity
- `prov:generatedAtTime` - Study date
- `prov:wasAssociatedWith` - Researcher
- `prov:used` - Data source

## SPARQL Queries

### List All Drugs
```sparql
PREFIX drug: <http://example.org/drug#>
SELECT ?drug ?name WHERE {
    ?drug a drug:Drug .
    ?drug rdfs:label ?name .
}
ORDER BY ?name
```

### Find Drug Interactions
```sparql
PREFIX ddi: <http://example.org/ddi#>
PREFIX drug: <http://example.org/drug#>
SELECT ?interaction ?severity ?mechanism ?evidence WHERE {
    ?interaction a ddi:DrugDrugInteraction .
    ?interaction ddi:involvesDrug ?drugA .
    ?interaction ddi:involvesDrug ?drugB .
    ?interaction ddi:severity ?severity .
    ?interaction ddi:mechanism ?mechanism .
    ?interaction ddi:evidence ?evidence .
    
    ?drugA rdfs:label "Aspirin" .
    ?drugB rdfs:label "Warfarin" .
}
```

### Get Interaction with Provenance
```sparql
PREFIX ddi: <http://example.org/ddi#>
PREFIX prov: <http://www.w3.org/ns/prov#>
SELECT ?interaction ?evidence ?study ?researcher ?date WHERE {
    ?interaction a ddi:DrugDrugInteraction .
    ?interaction ddi:evidence ?evidence .
    ?interaction prov:wasGeneratedBy ?study .
    ?study prov:wasAssociatedWith ?researcher .
    ?interaction prov:generatedAtTime ?date .
}
```

## Testing

### Verify Data Loading
```bash
# Check total triples
curl -X POST http://localhost:8182/sparql \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "query=SELECT (COUNT(*) as ?count) WHERE { ?s ?p ?o }"

# Check drug count
curl -X POST http://localhost:8182/sparql \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "query=PREFIX drug: <http://example.org/drug#> SELECT (COUNT(DISTINCT ?drug) as ?count) WHERE { ?drug a drug:Drug }"
```

### Test DDI API
```bash
# Test all drug combinations
curl -X POST http://localhost:8080/ddi -H "Content-Type: application/json" -d '{"drugA": "Aspirin", "drugB": "Warfarin"}'
curl -X POST http://localhost:8080/ddi -H "Content-Type: application/json" -d '{"drugA": "Ibuprofen", "drugB": "Metformin"}'
curl -X POST http://localhost:8080/ddi -H "Content-Type: application/json" -d '{"drugA": "Warfarin", "drugB": "Acetaminophen"}'
```

## Troubleshooting

### Common Issues

1. **Neptune Not Running**
   ```bash
   # Check if Neptune is running
   curl http://localhost:8182/sparql
   
   # Start services
   cd local && make up
   ```

2. **DDI API Not Running**
   ```bash
   # Check API health
   curl http://localhost:8080/health
   
   # Check logs
   cd local && make logs
   ```

3. **Data Loading Fails**
   ```bash
   # Check Neptune logs
   docker logs neptune-local
   
   # Try simple loader
   python load_ddi_simple.py
   ```

4. **SPARQL Query Errors**
   ```bash
   # Test basic query
   curl -X POST http://localhost:8182/sparql \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "query=SELECT ?s WHERE { ?s ?p ?o } LIMIT 1"
   ```

### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python load_ddi_simple.py
```

## Data Customization

### Adding New Drugs
Edit `ddi.ttl` and add new drug entries:
```turtle
drug:new_drug a drug:Drug ;
    rdfs:label "New Drug" ;
    drug:genericName "generic name" ;
    drug:class "drug class" ;
    drug:mechanism "mechanism of action" .
```

### Adding New Interactions
Add interaction entries:
```turtle
interaction:new_interaction a ddi:DrugDrugInteraction ;
    ddi:involvesDrug drug:drug1 ;
    ddi:involvesDrug drug:drug2 ;
    ddi:severity "Moderate" ;
    ddi:mechanism "Pharmacokinetic" ;
    ddi:evidence "Interaction description" ;
    ddi:confidence 0.75 .
```

### Reloading Data
```bash
# Clear existing data (if needed)
curl -X POST http://localhost:8182/sparql \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "update=CLEAR ALL"

# Reload data
python load_ddi_simple.py
```
