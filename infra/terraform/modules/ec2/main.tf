# Data source for latest Amazon Linux 2 AMI
data "aws_ami" "amazon_linux" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["amzn2-ami-hvm-*-x86_64-gp2"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# Key Pair for EC2 instance
resource "aws_key_pair" "ddi_key" {
  key_name   = "${var.project_name}-${var.environment}-key"
  public_key = file("${path.module}/ddi-key.pub")

  tags = {
    Name = "${var.project_name}-${var.environment}-key"
  }
}

# EC2 Instance
resource "aws_instance" "api_server" {
  ami                    = data.aws_ami.amazon_linux.id
  instance_type          = "t3.small"
  subnet_id              = var.subnet_id
  vpc_security_group_ids = [var.security_group_id]
  iam_instance_profile   = var.iam_instance_profile_name

  user_data = templatefile("${path.module}/user_data.sh", {
    api_image = var.api_image
    api_port  = var.api_port
  })

  tags = {
    Name = "${var.project_name}-${var.environment}-api-server"
  }
}

# Elastic IP for EC2 instance
resource "aws_eip" "api_server" {
  instance = aws_instance.api_server.id
  domain   = "vpc"

  tags = {
    Name = "${var.project_name}-${var.environment}-api-eip"
  }
}

# CloudWatch Log Group for EC2 logs
resource "aws_cloudwatch_log_group" "api_logs" {
  name              = "/aws/ec2/${var.project_name}-${var.environment}-api"
  retention_in_days = 7

  tags = {
    Name = "${var.project_name}-${var.environment}-api-logs"
  }
}