# Route53 Module Outputs

output "api_domain_name" {
  description = "API domain name"
  value       = aws_route53_record.api.fqdn
}

output "root_domain_name" {
  description = "Root domain name"
  value       = aws_route53_record.root.fqdn
}

output "www_domain_name" {
  description = "WWW domain name"
  value       = aws_route53_record.www.fqdn
}

output "zone_id" {
  description = "Route53 zone ID"
  value       = data.aws_route53_zone.main.zone_id
}
