variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "ddi"
}

variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "enable_neptune" {
  description = "Enable Neptune cluster creation"
  type        = bool
  default     = false
}

variable "create_route53_zone" {
  description = "Create Route53 hosted zone"
  type        = bool
  default     = false
}

variable "domain_name" {
  description = "Domain name for Route53 zone"
  type        = string
  default     = null
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "sandbox"
}

variable "api_image" {
  description = "Docker image for API container"
  type        = string
  default     = "nginx:alpine"
}

variable "api_port" {
  description = "Port for API container"
  type        = number
  default     = 8080
}