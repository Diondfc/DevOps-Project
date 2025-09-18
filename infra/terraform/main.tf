# AWS Knowledge Graph API Infrastructure
# Main Terraform configuration

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# Data sources
data "aws_availability_zones" "available" {
  state = "available"
}

# Local values
locals {
  common_tags = {
    Project     = var.project_name
    Environment = var.environment
    ManagedBy   = "terraform"
  }
}

# VPC Module
module "vpc" {
  source = "./modules/vpc"
  
  project_name = var.project_name
  environment  = var.environment
  vpc_cidr     = var.vpc_cidr
  azs          = data.aws_availability_zones.available.names
  
  tags = local.common_tags
}

# IAM Module
module "iam" {
  source = "./modules/iam"
  
  project_name = var.project_name
  environment  = var.environment
  
  tags = local.common_tags
}

# S3 Module
module "s3" {
  source = "./modules/s3"
  
  project_name = var.project_name
  environment  = var.environment
  
  tags = local.common_tags
}

# Neptune Module
module "neptune" {
  source = "./modules/neptune"
  
  project_name = var.project_name
  environment  = var.environment
  
  vpc_id              = module.vpc.vpc_id
  private_subnet_ids  = module.vpc.private_subnet_ids
  security_group_ids  = [module.vpc.neptune_security_group_id]
  
  tags = local.common_tags
}

# EC2 Module
module "ec2" {
  source = "./modules/ec2"
  
  project_name = var.project_name
  environment  = var.environment
  
  vpc_id              = module.vpc.vpc_id
  public_subnet_id    = module.vpc.public_subnet_ids[0]
  security_group_ids  = [module.vpc.ec2_security_group_id]
  
  neptune_endpoint = module.neptune.cluster_endpoint
  s3_bucket_name   = module.s3.bucket_name
  
  iam_instance_profile = module.iam.ec2_instance_profile_name
  
  tags = local.common_tags
}

# Route53 Module (Optional)
module "route53" {
  count  = var.enable_route53 ? 1 : 0
  source = "./modules/route53"
  
  project_name = var.project_name
  environment  = var.environment
  domain_name  = var.domain_name
  
  ec2_public_ip = module.ec2.public_ip
  
  tags = local.common_tags
}
