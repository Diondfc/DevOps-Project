# Outputs for AWS Knowledge Graph API Infrastructure

output "vpc_id" {
  description = "ID of the VPC"
  value       = module.vpc.vpc_id
}

output "public_subnet_ids" {
  description = "IDs of the public subnets"
  value       = module.vpc.public_subnet_ids
}

output "private_subnet_ids" {
  description = "IDs of the private subnets"
  value       = module.vpc.private_subnet_ids
}

output "neptune_endpoint" {
  description = "Neptune cluster endpoint"
  value       = module.neptune.cluster_endpoint
  sensitive   = true
}

output "neptune_port" {
  description = "Neptune cluster port"
  value       = module.neptune.cluster_port
}

output "s3_bucket_name" {
  description = "Name of the S3 bucket"
  value       = module.s3.bucket_name
}

output "ec2_public_ip" {
  description = "Public IP of the EC2 instance"
  value       = module.ec2.public_ip
}

output "ec2_public_dns" {
  description = "Public DNS of the EC2 instance"
  value       = module.ec2.public_dns
}

output "api_url" {
  description = "API URL"
  value       = var.enable_route53 ? "https://${var.domain_name}" : "http://${module.ec2.public_ip}:5000"
}
