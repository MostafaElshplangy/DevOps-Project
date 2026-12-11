# IMPORTANT: This is a conservative adoption configuration.
# All imported resources initially use ignore_changes = all so the first
# adoption cannot modify production infrastructure. Remove that protection
# only resource-by-resource after reviewing a refreshed plan.

resource "aws_vpc" "project" {
  cidr_block = "10.0.0.0/16"

  lifecycle {
    prevent_destroy = true
    ignore_changes  = all
  }
}

resource "aws_subnet" "public_2" {
  vpc_id            = aws_vpc.project.id
  cidr_block        = "10.0.16.0/20"
  availability_zone = "us-east-1b"

  lifecycle {
    prevent_destroy = true
    ignore_changes  = all
  }
}

resource "aws_internet_gateway" "project" {
  vpc_id = aws_vpc.project.id

  lifecycle {
    prevent_destroy = true
    ignore_changes  = all
  }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.project.id

  lifecycle {
    prevent_destroy = true
    ignore_changes  = all
  }
}

resource "aws_security_group" "project" {
  name        = "Project"
  description = "Project"
  vpc_id      = aws_vpc.project.id

  lifecycle {
    prevent_destroy = true
    ignore_changes  = all
  }
}

resource "aws_instance" "project_server" {
  ami                         = "ami-02fffd5f990bcc920"
  instance_type               = "t2.medium"
  key_name                    = "Project-Key"
  subnet_id                   = aws_subnet.public_2.id
  vpc_security_group_ids      = [aws_security_group.project.id]
  associate_public_ip_address = true

  root_block_device {
    device_name           = "/dev/sda1"
    volume_type           = "gp3"
    volume_size           = 20
    encrypted             = false
    delete_on_termination = true
  }

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 2
  }

  tags = {
    Name = "Project-Server"
  }

  lifecycle {
    prevent_destroy = true
    ignore_changes  = all
  }
}

# Import existing AWS objects into Terraform state; these blocks do not create
# replacement resources. The EC2 root EBS volume and primary ENI are managed
# through the instance and are deliberately not imported as separate resources.
import {
  to = aws_vpc.project
  id = "vpc-00f3fdc90465bb61f"
}

import {
  to = aws_subnet.public_2
  id = "subnet-0cb4e3531880dc320"
}

import {
  to = aws_internet_gateway.project
  id = "igw-0fb3ecbb161f5098f"
}

import {
  to = aws_route_table.public
  id = "rtb-0c3e91f1da581bf58"
}

import {
  to = aws_security_group.project
  id = "sg-09e48968c94d56b63"
}

import {
  to = aws_instance.project_server
  id = "i-07e8fed3fc80b6911"
}
