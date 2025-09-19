output "instance_id" {
  description = "ID of the EC2 instance"
  value       = aws_instance.api_server.id
}

output "public_ip" {
  description = "Public IP address of the EC2 instance"
  value       = aws_eip.api_server.public_ip
}

output "public_dns" {
  description = "Public DNS name of the EC2 instance"
  value       = aws_eip.api_server.public_dns
}

output "private_ip" {
  description = "Private IP address of the EC2 instance"
  value       = aws_instance.api_server.private_ip
}

output "key_name" {
  description = "Name of the key pair"
  value       = aws_key_pair.ddi_key.key_name
}

output "eip_id" {
  description = "ID of the Elastic IP"
  value       = aws_eip.api_server.id
}