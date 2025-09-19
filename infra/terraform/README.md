# DDI API - Terraform Infrastructure

This directory contains the Terraform configuration for deploying the DDI API infrastructure on AWS.

## 🏗️ Architecture Overview

The infrastructure includes:
- **VPC** with public and private subnets
- **EC2** instance in public subnet with EIP
- **S3** bucket for data ingestion
- **IAM** roles and policies
- **Neptune** cluster (optional)
- **Route53** hosted zone (optional)

## 📁 Structure

```
infra/terraform/
├── main.tf                 # Root configuration
├── variables.tf            # Input variables
├── outputs.tf              # Output values
├── providers.tf            # Provider configuration
├── versions.tf             # Terraform version constraints
├── terraform.tfvars.example # Example variables file
└── modules/
    ├── vpc/                # VPC module
    ├── s3/                 # S3 module
    ├── iam/                # IAM module
    ├── ec2/                # EC2 module
    ├── neptune/            # Neptune module (optional)
    └── route53/            # Route53 module (optional)
```

## 🚀 Quick Start (Sandbox Deployment)

### Prerequisites

1. **AWS CLI configured** with appropriate credentials
2. **Terraform installed** (>= 1.0)
3. **SSH key pair** for EC2 access

### Step 1: Create SSH Key Pair

```bash
# Generate SSH key pair
ssh-keygen -t rsa -b 4096 -f ddi-key -N ""

# Copy public key to EC2 module directory
cp ddi-key.pub modules/ec2/
```

### Step 2: Configure Variables

```bash
# Copy example variables file
cp terraform.tfvars.example terraform.tfvars

# Edit terraform.tfvars with your values
nano terraform.tfvars
```

**Example terraform.tfvars for sandbox:**
```hcl
project_name = "ddi"
aws_region   = "us-east-1"
environment  = "sandbox"

# Keep Neptune disabled for sandbox
enable_neptune = false

# Keep Route53 disabled for sandbox
create_route53_zone = false
domain_name         = "example.com"

# API configuration
api_image = "nginx:alpine"
api_port  = 8080
```

### Step 3: Deploy Infrastructure

```bash
# Initialize Terraform
terraform init

# Plan deployment
terraform plan

# Apply configuration
terraform apply
```

### Step 4: Access Your API

After deployment, you can access your API at:
```
http://<EC2_PUBLIC_IP>:8080
```

Get the public IP from Terraform outputs:
```bash
terraform output ec2_public_ip
```

## 🔧 Configuration Options

### Core Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `project_name` | Name of the project | `ddi` | No |
| `aws_region` | AWS region | `us-east-1` | No |
| `environment` | Environment name | `sandbox` | No |
| `api_image` | Docker image for API | `nginx:alpine` | No |
| `api_port` | Port for API container | `8080` | No |

### Optional Features

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `enable_neptune` | Enable Neptune cluster | `false` | No |
| `create_route53_zone` | Create Route53 zone | `false` | No |
| `domain_name` | Domain name for Route53 | `null` | No |

## 📊 Outputs

After deployment, Terraform provides these outputs:

- `ec2_public_ip` - Public IP of the EC2 instance
- `ec2_public_dns` - Public DNS name of the EC2 instance
- `api_url` - Complete URL to access the API
- `s3_bucket_name` - Name of the S3 bucket
- `vpc_id` - ID of the VPC
- `neptune_endpoint` - Neptune endpoint (if enabled)
- `route53_zone_id` - Route53 zone ID (if enabled)

## 🔒 Security Features

- **VPC with private subnets** for database isolation
- **Security groups** with minimal required access
- **IAM roles** with least privilege access
- **S3 bucket encryption** and public access blocking
- **Neptune encryption** at rest
- **CloudWatch logging** for monitoring

## 💰 Cost Optimization

For sandbox deployment:
- **t3.small** EC2 instance
- **Neptune disabled** by default
- **Route53 disabled** by default
- **Minimal S3 storage** with lifecycle policies

## 🧹 Cleanup

To destroy all resources:

```bash
terraform destroy
```

**Warning:** This will delete all resources created by Terraform.

## 🔍 Troubleshooting

### Common Issues

1. **SSH Key Not Found**
   - Ensure `ddi-key.pub` exists in `modules/ec2/`
   - Verify key permissions: `chmod 600 ddi-key.pub`

2. **IAM Permissions**
   - Ensure your AWS credentials have sufficient permissions
   - Required permissions: VPC, EC2, S3, IAM, Neptune (if enabled)

3. **Resource Limits**
   - Check AWS service limits in your region
   - Some resources may have default limits

### Logs and Monitoring

- **EC2 logs**: Check CloudWatch Logs group `/aws/ec2/ddi-sandbox-api`
- **API health**: Access `http://<EC2_IP>:8080/health`
- **SSH access**: `ssh -i ddi-key ec2-user@<EC2_IP>`

## 📚 Next Steps

1. **Enable Neptune**: Set `enable_neptune = true` for graph database
2. **Add Route53**: Set `create_route53_zone = true` for custom domain
3. **Deploy API**: Replace nginx with your DDI API container
4. **Add monitoring**: Configure CloudWatch alarms and dashboards
5. **Scale up**: Increase instance types and add load balancers

## 🤝 Contributing

When modifying the infrastructure:
1. Test changes in sandbox environment first
2. Update documentation
3. Follow Terraform best practices
4. Use meaningful commit messages
