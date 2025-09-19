# IAM Role for EC2 Instance
resource "aws_iam_role" "ec2_instance_role" {
  name = "${var.project_name}-${var.environment}-ec2-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name = "${var.project_name}-${var.environment}-ec2-role"
  }
}

# IAM Policy for EC2 Instance
resource "aws_iam_role_policy" "ec2_instance_policy" {
  name = "${var.project_name}-${var.environment}-ec2-policy"
  role = aws_iam_role.ec2_instance_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "ssm:GetParameter",
          "ssm:GetParameters",
          "ssm:GetParametersByPath",
          "ssm:DescribeParameters"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:DescribeLogStreams"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:ListBucket"
        ]
        Resource = [
          "arn:aws:s3:::${var.project_name}-ingest-*",
          "arn:aws:s3:::${var.project_name}-ingest-*/*"
        ]
      }
      # Neptune and Bedrock permissions commented out for now
      # {
      #   Effect = "Allow"
      #   Action = [
      #     "neptune-db:connect",
      #     "neptune-db:ReadDataViaQuery",
      #     "neptune-db:WriteDataViaQuery"
      #   ]
      #   Resource = "*"
      # },
      # {
      #   Effect = "Allow"
      #   Action = [
      #     "bedrock:InvokeModel",
      #     "bedrock:InvokeModelWithResponseStream"
      #   ]
      #   Resource = "*"
      # }
    ]
  })
}

# IAM Instance Profile for EC2
resource "aws_iam_instance_profile" "ec2_instance_profile" {
  name = "${var.project_name}-${var.environment}-ec2-profile"
  role = aws_iam_role.ec2_instance_role.name

  tags = {
    Name = "${var.project_name}-${var.environment}-ec2-profile"
  }
}

# IAM Role for Neptune Bulk Loader (scaffold)
resource "aws_iam_role" "neptune_bulk_loader_role" {
  name = "${var.project_name}-${var.environment}-neptune-bulk-loader-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "rds.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name = "${var.project_name}-${var.environment}-neptune-bulk-loader-role"
  }
}

# IAM Policy for Neptune Bulk Loader (scaffold)
resource "aws_iam_role_policy" "neptune_bulk_loader_policy" {
  name = "${var.project_name}-${var.environment}-neptune-bulk-loader-policy"
  role = aws_iam_role.neptune_bulk_loader_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:ListBucket"
        ]
        Resource = [
          "arn:aws:s3:::${var.project_name}-ingest-*",
          "arn:aws:s3:::${var.project_name}-ingest-*/*"
        ]
      }
    ]
  })
}