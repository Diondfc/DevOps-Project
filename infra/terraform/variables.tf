# Variables for AWS Knowledge Graph API Infrastructure

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "knowledge-graph-api"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}

variable "vpc_cidr" {
  description = "CIDR block for VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "enable_route53" {
  description = "Enable Route53 DNS management"
  type        = bool
  default     = false
}

variable "domain_name" {
  description = "Domain name for Route53 (if enabled)"
  type        = string
  default     = ""
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.medium"
}

variable "neptune_instance_class" {
  description = "Neptune instance class"
  type        = string
  default     = "db.t3.medium"
}
