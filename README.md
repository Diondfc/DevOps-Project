<<<<<<< HEAD
# AWS Knowledge Graph API with Bedrock Summarization

A comprehensive architecture for building a knowledge graph API using AWS services including VPC, EC2, Amazon Neptune, S3, and Bedrock for AI-powered summarization.

## Architecture Overview

This project implements a serverless knowledge graph solution with the following components:

- **VPC (10.0.0.0/16)**: Isolated network environment
- **Public Subnet**: EC2 instance running Flask API
- **Private Subnet**: Amazon Neptune graph database
- **S3 Bucket**: Data ingestion and storage
- **Bedrock**: AI-powered text summarization
- **Route53** (Optional): DNS management

## Request Flow

The system follows this request flow:

1. **Client Request** → API Gateway/EC2 Flask API
2. **Authentication** → IAM roles and policies
3. **Data Ingestion** → S3 bucket for RDF/Turtle files
4. **Graph Processing** → Amazon Neptune for graph operations
5. **AI Summarization** → Bedrock for intelligent text processing
6. **Response Generation** → Structured JSON response
7. **Client Response** → Formatted knowledge graph data

## Project Structure

```
/
├── infra/terraform/           # Infrastructure as Code
│   ├── main.tf              # Root Terraform configuration
│   └── modules/             # Reusable Terraform modules
│       ├── vpc/             # VPC and networking
│       ├── ec2/             # EC2 instances
│       ├── neptune/         # Neptune database
│       ├── s3/              # S3 buckets
│       ├── iam/             # IAM roles and policies
│       └── route53/         # DNS management (optional)
├── services/api/             # Flask API service
│   ├── app.py               # Main Flask application
│   ├── requirements.txt     # Python dependencies
│   └── config/              # Configuration files
├── data/sample/             # Sample data and loaders
│   ├── sample.rdf          # Sample RDF data
│   ├── loaders/            # Data loading scripts
│   └── schemas/            # Data schemas
├── local/                   # Local development
│   ├── docker-compose.yml  # Local services
│   └── neptune-local/      # Neptune Local setup
├── ops/gh-actions/         # CI/CD workflows
│   └── deploy.yml          # GitHub Actions deployment
├── postman/                # API testing
│   ├── collection.json     # Postman collection
│   └── environment.json    # Environment variables
└── docs/                   # Documentation
    ├── architecture.md     # System architecture
    ├── api.md             # API documentation
    └── runbooks/          # Operational runbooks
```

## Quick Start

### Local Development

1. **Start local services**:
   ```bash
   cd local
   docker-compose up -d
   ```

2. **Load sample data**:
   ```bash
   cd data/sample
   python loaders/load_sample_data.py
   ```

3. **Start API server**:
   ```bash
   cd services/api
   pip install -r requirements.txt
   python app.py
   ```

### AWS Deployment

1. **Initialize Terraform**:
   ```bash
   cd infra/terraform
   terraform init
   ```

2. **Plan deployment**:
   ```bash
   terraform plan
   ```

3. **Deploy infrastructure**:
   ```bash
   terraform apply
   ```

## Features

- **Graph Database**: Amazon Neptune for scalable graph operations
- **AI Integration**: Bedrock for intelligent text summarization
- **RESTful API**: Flask-based API with comprehensive endpoints
- **Data Ingestion**: S3-based data loading with RDF/Turtle support
- **Infrastructure as Code**: Complete Terraform automation
- **Local Development**: Docker Compose for local testing
- **CI/CD**: GitHub Actions for automated deployment
- **Monitoring**: CloudWatch integration and logging

## API Endpoints

- `GET /health` - Health check
- `POST /ingest` - Data ingestion endpoint
- `GET /entities` - List all entities
- `GET /entities/{id}` - Get specific entity
- `POST /query` - Graph query endpoint
- `POST /summarize` - AI summarization endpoint

## Environment Variables

- `NEPTUNE_ENDPOINT` - Neptune cluster endpoint
- `S3_BUCKET` - S3 bucket for data storage
- `BEDROCK_REGION` - AWS region for Bedrock
- `AWS_ACCESS_KEY_ID` - AWS access key
- `AWS_SECRET_ACCESS_KEY` - AWS secret key

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details
=======
# DevOps-Project
>>>>>>> 46448eb027551de096b6219127b2aaf3216aa604
