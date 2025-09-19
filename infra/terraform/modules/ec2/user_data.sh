#!/bin/bash

# Update system
yum update -y

# Install Docker
yum install -y docker
systemctl start docker
systemctl enable docker
usermod -a -G docker ec2-user

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Create API directory
mkdir -p /opt/ddi-api
cd /opt/ddi-api

# Create docker-compose.yml
cat > docker-compose.yml << EOF
version: '3.8'
services:
  api:
    image: ${api_image}
    ports:
      - "${api_port}:${api_port}"
    environment:
      - PORT=${api_port}
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:${api_port}/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
EOF

# Start the API container
docker-compose up -d

# Create a simple health check script
cat > /opt/ddi-api/health_check.sh << 'EOF'
#!/bin/bash
curl -f http://localhost:8080/health || exit 1
EOF

chmod +x /opt/ddi-api/health_check.sh

# Add health check to crontab
echo "*/5 * * * * /opt/ddi-api/health_check.sh" | crontab -

# Log the deployment
echo "DDI API deployed successfully at $(date)" >> /var/log/ddi-deployment.log