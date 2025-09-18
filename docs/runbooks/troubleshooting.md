# Troubleshooting Runbook

## Overview

This runbook provides troubleshooting procedures for common issues with the Knowledge Graph API.

## Quick Diagnostics

### 1. Health Check
```bash
# Check API health
curl -f http://localhost:5000/health

# Check specific services
curl -f http://localhost:5000/health | jq '.services'
```

### 2. Service Status
```bash
# Check Docker services
docker-compose ps

# Check service logs
docker-compose logs api
docker-compose logs neptune-local
```

### 3. Resource Usage
```bash
# Check system resources
docker stats

# Check disk space
df -h

# Check memory usage
free -h
```

## Common Issues and Solutions

### 1. Neptune Connection Issues

#### Symptoms
- API returns 500 errors
- "Neptune connection failed" in logs
- Health check shows Neptune as unhealthy

#### Diagnosis
```bash
# Check Neptune service status
docker-compose logs neptune-local

# Test Neptune connectivity
telnet localhost 8182

# Check Neptune health
curl http://localhost:8182/status
```

#### Solutions
```bash
# Restart Neptune service
docker-compose restart neptune-local

# Check Neptune configuration
docker-compose exec neptune-local cat /opt/neptune/conf/neptune.yaml

# Clear Neptune data and restart
docker-compose down -v
docker-compose up -d neptune-local
```

### 2. API Service Issues

#### Symptoms
- API not responding
- 502/503 errors
- Service crashes

#### Diagnosis
```bash
# Check API logs
docker-compose logs api

# Check API process
docker-compose exec api ps aux

# Test API endpoints
curl -v http://localhost:5000/health
```

#### Solutions
```bash
# Restart API service
docker-compose restart api

# Check API configuration
docker-compose exec api cat /app/.env

# Rebuild API container
docker-compose build --no-cache api
docker-compose up -d api
```

### 3. Data Loading Issues

#### Symptoms
- Empty graph after data loading
- Data loader fails
- RDF parsing errors

#### Diagnosis
```bash
# Check data loader logs
docker-compose logs data-loader

# Verify RDF file format
docker-compose exec data-loader python -c "
from rdflib import Graph
g = Graph()
g.parse('/app/data/sample.rdf', format='turtle')
print(f'Triples: {len(g)}')
"

# Check Neptune data
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "g.V().count()"}'
```

#### Solutions
```bash
# Reload data
docker-compose --profile loader up data-loader

# Clear and reload data
docker-compose exec neptune-local rm -rf /var/lib/neptune/data/*
docker-compose restart neptune-local
docker-compose --profile loader up data-loader
```

### 4. S3 Integration Issues

#### Symptoms
- File upload/download failures
- S3 access denied errors
- MinIO connection issues

#### Diagnosis
```bash
# Check MinIO service
docker-compose logs s3-local

# Test MinIO connectivity
curl http://localhost:9000/minio/health/live

# Check S3 configuration
docker-compose exec api env | grep S3
```

#### Solutions
```bash
# Restart MinIO service
docker-compose restart s3-local

# Check MinIO credentials
docker-compose exec s3-local cat /data/.minio.sys/config/config.json

# Reset MinIO data
docker-compose down -v
docker-compose up -d s3-local
```

### 5. Bedrock Mock Issues

#### Symptoms
- Summarization API failures
- Mock service not responding
- AI functionality not working

#### Diagnosis
```bash
# Check Bedrock mock logs
docker-compose logs bedrock-mock

# Test mock service
curl http://localhost:1080/status

# Test summarization
curl -X POST http://localhost:5000/summarize \
  -H "Content-Type: application/json" \
  -d '{"text": "Test text", "max_length": 10}'
```

#### Solutions
```bash
# Restart Bedrock mock
docker-compose restart bedrock-mock

# Check mock configuration
docker-compose exec bedrock-mock cat /config/init.json

# Rebuild mock service
docker-compose build --no-cache bedrock-mock
docker-compose up -d bedrock-mock
```

## Performance Issues

### 1. Slow API Responses

#### Diagnosis
```bash
# Check API response times
curl -w "@curl-format.txt" -o /dev/null -s http://localhost:5000/health

# Check Neptune query performance
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "g.V().count()"}'
```

#### Solutions
```bash
# Optimize Neptune queries
# Use indexes for frequently queried properties
# Implement query caching
# Scale up Neptune instance
```

### 2. High Memory Usage

#### Diagnosis
```bash
# Check memory usage
docker stats

# Check specific container memory
docker-compose exec api free -h

# Check Neptune memory
docker-compose exec neptune-local free -h
```

#### Solutions
```bash
# Increase container memory limits
# Optimize application code
# Implement memory monitoring
# Scale up instances
```

### 3. Disk Space Issues

#### Diagnosis
```bash
# Check disk usage
df -h

# Check Docker volumes
docker system df

# Check specific volumes
docker volume ls
docker volume inspect local_neptune_data
```

#### Solutions
```bash
# Clean up Docker volumes
docker system prune -a

# Clean up old images
docker image prune -a

# Increase disk space
# Implement log rotation
```

## Network Issues

### 1. Port Conflicts

#### Diagnosis
```bash
# Check port usage
netstat -tulpn | grep :5000
netstat -tulpn | grep :8182

# Check Docker port mapping
docker-compose ps
```

#### Solutions
```bash
# Change port mappings in docker-compose.yml
# Kill conflicting processes
sudo lsof -ti:5000 | xargs kill -9

# Use different ports
```

### 2. DNS Resolution Issues

#### Diagnosis
```bash
# Test DNS resolution
nslookup neptune-local
nslookup api

# Check /etc/hosts
cat /etc/hosts
```

#### Solutions
```bash
# Add entries to /etc/hosts
echo "127.0.0.1 neptune-local" >> /etc/hosts

# Use IP addresses instead of hostnames
# Check Docker network configuration
```

## Log Analysis

### 1. Application Logs

```bash
# View API logs
docker-compose logs -f api

# View specific log levels
docker-compose logs api | grep ERROR

# Follow logs in real-time
docker-compose logs -f --tail=100 api
```

### 2. System Logs

```bash
# View system logs
journalctl -u docker

# View kernel logs
dmesg | tail -20

# Check Docker daemon logs
journalctl -u docker.service
```

### 3. Log Parsing

```bash
# Parse JSON logs
docker-compose logs api | jq '.'

# Filter by timestamp
docker-compose logs api | grep "2024-01-01"

# Count error occurrences
docker-compose logs api | grep -c ERROR
```

## Monitoring and Alerting

### 1. Health Monitoring

```bash
# Create health check script
cat > health_check.sh << 'EOF'
#!/bin/bash
API_URL="http://localhost:5000"
HEALTH=$(curl -s $API_URL/health | jq -r '.status')
if [ "$HEALTH" != "healthy" ]; then
    echo "API is unhealthy: $HEALTH"
    exit 1
fi
echo "API is healthy"
EOF

chmod +x health_check.sh
```

### 2. Performance Monitoring

```bash
# Monitor API response times
while true; do
    curl -w "Time: %{time_total}s\n" -o /dev/null -s http://localhost:5000/health
    sleep 5
done
```

### 3. Resource Monitoring

```bash
# Monitor resource usage
while true; do
    echo "$(date): $(docker stats --no-stream --format 'table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}')"
    sleep 10
done
```

## Recovery Procedures

### 1. Complete Service Restart

```bash
# Stop all services
docker-compose down

# Clean up volumes (if needed)
docker-compose down -v

# Start services
docker-compose up -d

# Wait for services to be ready
sleep 30

# Load data
docker-compose --profile loader up data-loader
```

### 2. Data Recovery

```bash
# Backup current data
docker-compose exec neptune-local tar -czf /tmp/neptune-backup.tar.gz /var/lib/neptune/data

# Restore from backup
docker-compose exec neptune-local tar -xzf /tmp/neptune-backup.tar.gz -C /
```

### 3. Configuration Recovery

```bash
# Reset to default configuration
git checkout HEAD -- docker-compose.yml
git checkout HEAD -- services/api/.env

# Rebuild services
docker-compose build --no-cache
docker-compose up -d
```

## Escalation Procedures

### 1. Level 1 - Basic Troubleshooting
- Check service status
- Review logs
- Restart services
- Verify configuration

### 2. Level 2 - Advanced Troubleshooting
- Analyze performance metrics
- Check system resources
- Review network configuration
- Test individual components

### 3. Level 3 - Expert Support
- Contact AWS support
- Engage development team
- Review architecture
- Implement workarounds

## Prevention

### 1. Regular Maintenance
- Update dependencies
- Apply security patches
- Monitor resource usage
- Review logs regularly

### 2. Monitoring Setup
- Set up health checks
- Configure alerts
- Monitor performance
- Track errors

### 3. Documentation
- Keep runbooks updated
- Document known issues
- Share solutions
- Train team members
