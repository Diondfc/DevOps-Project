output "cluster_id" {
  description = "ID of the Neptune cluster"
  value       = aws_neptune_cluster.main.id
}

output "cluster_arn" {
  description = "ARN of the Neptune cluster"
  value       = aws_neptune_cluster.main.arn
}

output "endpoint" {
  description = "Neptune cluster endpoint"
  value       = aws_neptune_cluster.main.endpoint
}

output "port" {
  description = "Neptune cluster port"
  value       = aws_neptune_cluster.main.port
}

output "reader_endpoint" {
  description = "Neptune cluster reader endpoint"
  value       = aws_neptune_cluster.main.reader_endpoint
}

output "hosted_zone_id" {
  description = "Neptune cluster hosted zone ID"
  value       = aws_neptune_cluster.main.hosted_zone_id
}

output "cluster_identifier" {
  description = "Neptune cluster identifier"
  value       = aws_neptune_cluster.main.cluster_identifier
}