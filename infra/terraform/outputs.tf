output "vpc_id" {
  description = "ID of the VPC"
  value       = module.vpc.vpc_id
}

output "public_subnet_id" {
  description = "ID of the public subnet"
  value       = module.vpc.public_subnet_id
}

output "private_subnet_id" {
  description = "ID of the private subnet"
  value       = module.vpc.private_subnet_id
}

output "s3_bucket_name" {
  description = "Name of the S3 bucket"
  value       = module.s3.bucket_name
}

output "s3_bucket_arn" {
  description = "ARN of the S3 bucket"
  value       = module.s3.bucket_arn
}

output "ec2_public_ip" {
  description = "Public IP address of the EC2 instance"
  value       = module.ec2.public_ip
}

output "ec2_public_dns" {
  description = "Public DNS name of the EC2 instance"
  value       = module.ec2.public_dns
}

output "api_url" {
  description = "URL to access the API"
  value       = "http://${module.ec2.public_ip}:${var.api_port}"
}

output "neptune_endpoint" {
  description = "Neptune cluster endpoint"
  value       = var.enable_neptune ? module.neptune[0].endpoint : null
}

output "neptune_port" {
  description = "Neptune cluster port"
  value       = var.enable_neptune ? module.neptune[0].port : null
}

output "route53_zone_id" {
  description = "Route53 hosted zone ID"
  value       = var.create_route53_zone ? module.route53[0].zone_id : null
}

output "api_domain" {
  description = "API domain name"
  value       = var.create_route53_zone ? "api.${var.domain_name}" : null
}