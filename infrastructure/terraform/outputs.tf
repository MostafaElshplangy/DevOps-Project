output "ec2_instance_id" {
  description = "Existing NovaCart EC2 instance ID."
  value       = aws_instance.project_server.id
}

output "ec2_private_ip" {
  description = "Existing EC2 private IP address."
  value       = aws_instance.project_server.private_ip
}

output "vpc_id" {
  description = "Adopted project VPC ID."
  value       = aws_vpc.project.id
}

output "subnet_id" {
  description = "Adopted public subnet ID."
  value       = aws_subnet.public_2.id
}
