# Makefile for Knowledge Graph API local development

.PHONY: help up down logs reload clean build test

# Default target
help:
	@echo "Available targets:"
	@echo "  up      - Start all services"
	@echo "  down    - Stop all services"
	@echo "  logs    - Show logs for all services"
	@echo "  reload  - Restart all services"
	@echo "  clean   - Stop services and remove volumes"
	@echo "  build   - Build all Docker images"
	@echo "  test    - Run tests"

# Start all services
up:
	@echo "Starting Knowledge Graph API services..."
	docker-compose up -d
	@echo "Services started. API available at http://localhost:8080"

# Stop all services
down:
	@echo "Stopping Knowledge Graph API services..."
	docker-compose down

# Show logs for all services
logs:
	@echo "Showing logs for all services..."
	docker-compose logs -f

# Restart all services
reload: down up
	@echo "Services reloaded"

# Clean up (stop and remove volumes)
clean:
	@echo "Cleaning up services and volumes..."
	docker-compose down -v
	docker system prune -f

# Build all Docker images
build:
	@echo "Building Docker images..."
	docker-compose build --no-cache

# Run tests
test:
	@echo "Running tests..."
	docker-compose exec api python -m pytest tests/ -v

# Show service status
status:
	@echo "Service status:"
	docker-compose ps

# Show service health
health:
	@echo "Checking service health..."
	@echo "API Health:"
	@curl -s http://localhost:8080/health | jq . || echo "API not responding"
	@echo "Neptune Health:"
	@curl -s http://localhost:8182/status || echo "Neptune not responding"
	@echo "Bedrock Mock Health:"
	@curl -s http://localhost:8090/health || echo "Bedrock Mock not responding"
