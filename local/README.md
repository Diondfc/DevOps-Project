# Phase 1 - Local Development Setup

This directory contains the Phase 1 local-first development environment for the Knowledge Graph API.

## Services

- **Neptune Local** (port 8182): Amazon's official Docker image for local graph database
- **DDI API** (port 8080): Flask API for drug-drug interaction analysis
- **Bedrock Mock** (port 8090): Mock service simulating Bedrock summarization

## Quick Start

### Using Makefile (Recommended)

```bash
# Start all services
make up

# Load DDI sample data
cd ../data/sample
python load_ddi_simple.py

# Test DDI API
curl -X POST http://localhost:8080/ddi \
  -H "Content-Type: application/json" \
  -d '{"drugA": "Aspirin", "drugB": "Warfarin"}'

# View logs
make logs

# Check health
make health

# Stop services
make down

# Restart services
make reload

# Clean up (removes volumes)
make clean
```

### Using Docker Compose

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Environment Variables

Copy `env.example` to `.env` and modify as needed:

```bash
cp env.example .env
```

Default values:
- `NEPTUNE_ENDPOINT=http://neptune-local:8182`
- `BEDROCK_ENDPOINT=http://bedrock-mock:8090`
- `AWS_REGION=us-east-1`

## Service URLs

- **API**: http://localhost:8080
- **Neptune**: ws://localhost:8182/gremlin
- **Bedrock Mock**: http://localhost:8090

## API Endpoints

- `GET /health` - Health check
- `POST /ddi` - Analyze drug-drug interactions (POST)
- `GET /ddi?q=drugA,drugB` - Analyze drug-drug interactions (GET)
- `GET /drugs` - List available drugs

## Testing

### Health Check
```bash
curl http://localhost:8080/health
```

### Analyze Drug-Drug Interaction (POST)
```bash
curl -X POST http://localhost:8080/ddi \
  -H "Content-Type: application/json" \
  -d '{"drugA": "Aspirin", "drugB": "Warfarin"}'
```

### Analyze Drug-Drug Interaction (GET)
```bash
curl "http://localhost:8080/ddi?q=Aspirin,Warfarin"
```

### List Available Drugs
```bash
curl http://localhost:8080/drugs
```

## Makefile Targets

- `make up` - Start all services
- `make down` - Stop all services
- `make logs` - Show logs for all services
- `make reload` - Restart all services
- `make clean` - Stop services and remove volumes
- `make build` - Build all Docker images
- `make test` - Run tests
- `make status` - Show service status
- `make health` - Check service health

## Troubleshooting

### Services not starting
```bash
# Check service status
make status

# View logs
make logs

# Restart services
make reload
```

### Port conflicts
```bash
# Check port usage
netstat -tulpn | grep :8080
netstat -tulpn | grep :8182
netstat -tulpn | grep :8090
```

### Clean restart
```bash
# Stop and clean everything
make clean

# Start fresh
make up
```