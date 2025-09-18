# Deployment Runbook

## Overview

This runbook provides step-by-step instructions for deploying the Knowledge Graph API to AWS using Terraform and GitHub Actions.

## Prerequisites

### Required Tools
- AWS CLI v2
- Terraform >= 1.0
- Docker
- Git
- Python 3.11+

### AWS Account Setup
1. Create AWS account with appropriate permissions
2. Configure AWS CLI with credentials
3. Create S3 bucket for Terraform state
4. Set up Route53 hosted zone (optional)

### GitHub Repository Setup
1. Fork or clone the repository
2. Set up GitHub Actions secrets
3. Configure branch protection rules

## Environment Setup

### 1. Local Development

```bash
# Clone repository
git clone <repository-url>
cd knowledge-graph-api

# Set up Python environment
cd services/api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Set up environment variables
cp env.example .env
# Edit .env with your configuration
```

### 2. AWS Configuration

```bash
# Configure AWS CLI
aws configure

# Create S3 bucket for Terraform state
aws s3 mb s3://your-terraform-state-bucket

# Set up Terraform backend
cd infra/terraform
# Edit backend.tf with your S3 bucket name
```

## Deployment Process

### 1. Infrastructure Deployment

#### Manual Deployment

```bash
# Initialize Terraform
cd infra/terraform
terraform init

# Plan deployment
terraform plan -var="environment=dev"

# Apply changes
terraform apply -var="environment=dev"

# Save outputs
terraform output -json > outputs.json
```

#### Automated Deployment

1. Push changes to `main` branch
2. GitHub Actions will automatically:
   - Run tests and validation
   - Build Docker images
   - Deploy infrastructure
   - Deploy application

### 2. Application Deployment

#### Local Deployment

```bash
# Start local services
cd local
docker-compose up -d

# Load sample data
docker-compose --profile loader up data-loader

# Verify deployment
curl http://localhost:5000/health
```

#### AWS Deployment

```bash
# Deploy using Terraform
cd infra/terraform
terraform apply -var="environment=prod"

# Verify deployment
API_URL=$(terraform output -raw api_url)
curl $API_URL/health
```

## Configuration Management

### Environment Variables

#### Development
```env
NEPTUNE_ENDPOINT=localhost
NEPTUNE_PORT=8182
S3_BUCKET_NAME=knowledge-graph-data-dev
AWS_REGION=us-east-1
FLASK_ENV=development
```

#### Production
```env
NEPTUNE_ENDPOINT=your-neptune-cluster.region.neptune.amazonaws.com
NEPTUNE_PORT=8182
S3_BUCKET_NAME=knowledge-graph-data-prod
AWS_REGION=us-east-1
FLASK_ENV=production
```

### Terraform Variables

```hcl
# terraform.tfvars
aws_region = "us-east-1"
project_name = "knowledge-graph-api"
environment = "prod"
vpc_cidr = "10.0.0.0/16"
instance_type = "t3.medium"
neptune_instance_class = "db.t3.medium"
enable_route53 = true
domain_name = "api.yourdomain.com"
```

## Monitoring and Verification

### 1. Health Checks

```bash
# API health
curl https://api.yourdomain.com/health

# Neptune health
aws neptune describe-db-clusters --db-cluster-identifier your-cluster

# S3 bucket
aws s3 ls s3://your-bucket-name
```

### 2. Log Monitoring

```bash
# CloudWatch logs
aws logs describe-log-groups --log-group-name-prefix /aws/ec2/knowledge-graph

# Application logs
aws logs get-log-events --log-group-name /aws/ec2/knowledge-graph-api --log-stream-name your-stream
```

### 3. Performance Monitoring

```bash
# EC2 metrics
aws cloudwatch get-metric-statistics \
  --namespace AWS/EC2 \
  --metric-name CPUUtilization \
  --dimensions Name=InstanceId,Value=your-instance-id \
  --start-time 2024-01-01T00:00:00Z \
  --end-time 2024-01-01T23:59:59Z \
  --period 3600 \
  --statistics Average
```

## Rollback Procedures

### 1. Application Rollback

```bash
# Rollback to previous version
aws ecs update-service \
  --cluster your-cluster \
  --service your-service \
  --task-definition previous-task-definition

# Or rollback EC2 instance
aws ec2 create-image \
  --instance-id your-instance-id \
  --name "rollback-image-$(date +%Y%m%d%H%M%S)"
```

### 2. Infrastructure Rollback

```bash
# Rollback Terraform changes
cd infra/terraform
terraform plan -destroy
terraform destroy

# Restore from backup
aws neptune restore-db-cluster-from-snapshot \
  --db-cluster-identifier restored-cluster \
  --snapshot-identifier your-snapshot
```

## Troubleshooting

### Common Issues

#### 1. Neptune Connection Issues
```bash
# Check security groups
aws ec2 describe-security-groups --group-ids your-sg-id

# Check VPC endpoints
aws ec2 describe-vpc-endpoints

# Test connectivity
telnet your-neptune-endpoint 8182
```

#### 2. S3 Access Issues
```bash
# Check IAM policies
aws iam get-policy --policy-arn your-policy-arn

# Test S3 access
aws s3 ls s3://your-bucket-name
```

#### 3. API Service Issues
```bash
# Check EC2 instance status
aws ec2 describe-instances --instance-ids your-instance-id

# Check application logs
ssh -i your-key.pem ec2-user@your-instance-ip
sudo journalctl -u knowledge-graph-api.service
```

### Debug Commands

```bash
# Check all resources
terraform show

# Validate configuration
terraform validate

# Check plan
terraform plan -detailed-exitcode

# List resources
terraform state list
```

## Security Considerations

### 1. Network Security
- Use private subnets for databases
- Implement security groups with least privilege
- Enable VPC Flow Logs

### 2. Data Security
- Enable encryption at rest and in transit
- Use IAM roles instead of access keys
- Implement data classification

### 3. Application Security
- Regular security updates
- Input validation and sanitization
- Rate limiting and DDoS protection

## Maintenance

### 1. Regular Updates
- Update dependencies monthly
- Apply security patches immediately
- Review and rotate credentials

### 2. Backup Procedures
- Daily Neptune snapshots
- S3 cross-region replication
- Configuration backup

### 3. Monitoring
- Set up CloudWatch alarms
- Monitor resource utilization
- Track API performance metrics

## Support and Escalation

### 1. Internal Support
- Check logs and metrics first
- Review recent changes
- Test in development environment

### 2. AWS Support
- Create support case for AWS issues
- Provide detailed error information
- Include relevant logs and metrics

### 3. Emergency Contacts
- On-call engineer: +1-XXX-XXX-XXXX
- AWS Support: https://console.aws.amazon.com/support
- GitHub Issues: https://github.com/your-repo/issues
