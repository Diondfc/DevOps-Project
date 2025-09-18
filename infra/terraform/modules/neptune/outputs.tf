# Neptune Module Outputs

output "cluster_id" {
  description = "ID of the Neptune cluster"
  value       = aws_neptune_cluster.main.id
}

output "cluster_arn" {
  description = "ARN of the Neptune cluster"
  value       = aws_neptune_cluster.main.arn
}

output "cluster_endpoint" {
  description = "Neptune cluster endpoint"
  value       = aws_neptune_cluster.main.endpoint
}

output "cluster_port" {
  description = "Neptune cluster port"
  value       = aws_neptune_cluster.main.port
}

output "cluster_reader_endpoint" {
  description = "Neptune cluster reader endpoint"
  value       = aws_neptune_cluster.main.reader_endpoint
}

output "cluster_hosted_zone_id" {
  description = "Neptune cluster hosted zone ID"
  value       = aws_neptune_cluster.main.hosted_zone_id
}

output "subnet_group_name" {
  description = "Name of the Neptune subnet group"
  value       = aws_neptune_subnet_group.main.name
}
