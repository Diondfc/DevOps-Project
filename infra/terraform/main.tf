# VPC Module
module "vpc" {
  source = "./modules/vpc"
  
  project_name = var.project_name
  environment  = var.environment
  vpc_cidr     = "10.0.0.0/16"
  public_cidr  = "10.0.1.0/24"
  private_cidr = "10.0.2.0/24"
  api_port     = var.api_port
}

# S3 Module
module "s3" {
  source = "./modules/s3"

  project_name = var.project_name
  environment  = var.environment
  tags         = {}
}

# IAM Module
module "iam" {
  source = "./modules/iam"

  project_name = var.project_name
  environment  = var.environment
}

# EC2 Module
module "ec2" {
  source = "./modules/ec2"

  project_name              = var.project_name
  environment               = var.environment
  vpc_id                    = module.vpc.vpc_id
  subnet_id                 = module.vpc.public_subnet_id
  security_group_id         = module.vpc.api_security_group_id
  iam_instance_profile_name = module.iam.ec2_instance_profile_name
  api_image                 = var.api_image
  api_port                  = var.api_port
}

# Neptune Module (conditional)
module "neptune" {
  count  = var.enable_neptune ? 1 : 0
  source = "./modules/neptune"

  project_name      = var.project_name
  environment       = var.environment
  vpc_id            = module.vpc.vpc_id
  subnet_ids        = [module.vpc.private_subnet_id]
  security_group_id = module.vpc.neptune_security_group_id
}

# Route53 Module (conditional)
module "route53" {
  count  = var.create_route53_zone ? 1 : 0
  source = "./modules/route53"

  domain_name   = var.domain_name
  ec2_public_ip = module.ec2.public_ip
  project_name  = var.project_name
  environment   = var.environment
}