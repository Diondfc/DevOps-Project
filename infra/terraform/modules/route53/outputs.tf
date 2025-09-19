output "zone_id" {
  description = "Route53 hosted zone ID"
  value       = aws_route53_zone.main.zone_id
}

output "name_servers" {
  description = "Route53 hosted zone name servers"
  value       = aws_route53_zone.main.name_servers
}

output "api_domain" {
  description = "API domain name"
  value       = "api.${var.domain_name}"
}

output "root_domain" {
  description = "Root domain name"
  value       = var.domain_name
}