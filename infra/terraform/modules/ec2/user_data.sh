#!/bin/bash

# Update system
yum update -y

# Install Python 3 and pip
yum install -y python3 python3-pip git

# Install Docker
yum install -y docker
systemctl start docker
systemctl enable docker
usermod -a -G docker ec2-user

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Install AWS CLI v2
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
./aws/install

# Create application directory
mkdir -p /opt/knowledge-graph-api
cd /opt/knowledge-graph-api

# Clone the repository (replace with your actual repository URL)
# git clone https://github.com/your-username/knowledge-graph-api.git .

# For now, create a basic structure
mkdir -p services/api data/sample local

# Create environment file
cat > /opt/knowledge-graph-api/.env << EOF
NEPTUNE_ENDPOINT=${neptune_endpoint}
S3_BUCKET_NAME=${s3_bucket_name}
AWS_REGION=${aws_region}
FLASK_ENV=production
FLASK_DEBUG=False
EOF

# Create systemd service for the API
cat > /etc/systemd/system/knowledge-graph-api.service << EOF
[Unit]
Description=Knowledge Graph API
After=network.target

[Service]
Type=simple
User=ec2-user
WorkingDirectory=/opt/knowledge-graph-api
Environment=PATH=/usr/local/bin:/usr/bin:/bin
ExecStart=/usr/bin/python3 services/api/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start the service
systemctl daemon-reload
systemctl enable knowledge-graph-api.service

# Set proper permissions
chown -R ec2-user:ec2-user /opt/knowledge-graph-api

# Install Python dependencies
pip3 install flask boto3 gremlinpython requests

# Start the service
systemctl start knowledge-graph-api.service
