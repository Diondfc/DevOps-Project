# Neptune Module
# Creates Neptune cluster and subnet group

# Neptune Subnet Group
resource "aws_neptune_subnet_group" "main" {
  name       = "${var.project_name}-${var.environment}-neptune-subnet-group"
  subnet_ids = var.private_subnet_ids

  tags = merge(var.tags, {
    Name = "${var.project_name}-${var.environment}-neptune-subnet-group"
  })
}

# Neptune Parameter Group
resource "aws_neptune_parameter_group" "main" {
  family = "neptune1.2"
  name   = "${var.project_name}-${var.environment}-neptune-params"

  parameter {
    name  = "neptune_enable_audit_log"
    value = "1"
  }

  parameter {
    name  = "neptune_query_timeout"
    value = "120000"
  }

  tags = merge(var.tags, {
    Name = "${var.project_name}-${var.environment}-neptune-params"
  })
}

# Neptune Cluster
resource "aws_neptune_cluster" "main" {
  cluster_identifier                  = "${var.project_name}-${var.environment}-neptune"
  engine                             = "neptune"
  engine_version                     = "1.2.0.2"
  backup_retention_period            = 7
  preferred_backup_window            = "07:00-09:00"
  preferred_maintenance_window       = "sun:09:00-sun:11:00"
  skip_final_snapshot                = true
  final_snapshot_identifier          = "${var.project_name}-${var.environment}-neptune-final-snapshot"
  iam_database_authentication_enabled = true
  apply_immediately                  = true
  vpc_security_group_ids             = var.security_group_ids
  db_subnet_group_name               = aws_neptune_subnet_group.main.name
  db_cluster_parameter_group_name    = aws_neptune_parameter_group.main.name

  tags = merge(var.tags, {
    Name = "${var.project_name}-${var.environment}-neptune"
  })
}

# Neptune Cluster Instance
resource "aws_neptune_cluster_instance" "main" {
  count              = 1
  cluster_identifier = aws_neptune_cluster.main.id
  engine             = "neptune"
  instance_class     = var.instance_class
  apply_immediately  = true

  tags = merge(var.tags, {
    Name = "${var.project_name}-${var.environment}-neptune-instance-${count.index + 1}"
  })
}
