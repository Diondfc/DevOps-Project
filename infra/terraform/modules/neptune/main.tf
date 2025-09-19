# Neptune Subnet Group
resource "aws_neptune_subnet_group" "main" {
  name       = "${var.project_name}-${var.environment}-neptune-subnet-group"
  subnet_ids = var.subnet_ids

  tags = {
    Name = "${var.project_name}-${var.environment}-neptune-subnet-group"
  }
}

# Neptune Cluster Parameter Group
resource "aws_neptune_cluster_parameter_group" "main" {
  family = "neptune1.2"
  name   = "${var.project_name}-${var.environment}-neptune-cluster-params"

  parameter {
    name  = "neptune_query_timeout"
    value = "120000"
  }

  parameter {
    name  = "neptune_enable_audit_log"
    value = "1"
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-neptune-cluster-params"
  }
}

# Neptune DB Parameter Group
resource "aws_neptune_parameter_group" "main" {
  family = "neptune1.2"
  name   = "${var.project_name}-${var.environment}-neptune-db-params"

  parameter {
    name  = "neptune_query_timeout"
    value = "120000"
  }

  parameter {
    name  = "neptune_enable_audit_log"
    value = "1"
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-neptune-db-params"
  }
}

# Neptune Cluster
resource "aws_neptune_cluster" "main" {
  cluster_identifier                  = "${var.project_name}-${var.environment}-neptune-cluster"
  engine                              = "neptune"
  engine_version                      = "1.2.0.2"
  backup_retention_period             = 7
  preferred_backup_window             = "07:00-09:00"
  preferred_maintenance_window        = "sun:09:00-sun:11:00"
  skip_final_snapshot                 = true
  storage_encrypted                   = true
  neptune_subnet_group_name           = aws_neptune_subnet_group.main.name
  vpc_security_group_ids              = [var.security_group_id]
  iam_database_authentication_enabled = true

  tags = {
    Name = "${var.project_name}-${var.environment}-neptune-cluster"
  }
}

# Neptune Cluster Instance
resource "aws_neptune_cluster_instance" "main" {
  count              = 1
  cluster_identifier = aws_neptune_cluster.main.id
  engine             = "neptune"
  instance_class     = "db.t3.medium"

  tags = {
    Name = "${var.project_name}-${var.environment}-neptune-instance-${count.index + 1}"
  }
}