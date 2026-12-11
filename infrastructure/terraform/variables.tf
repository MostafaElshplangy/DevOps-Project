variable "aws_region" {
  description = "AWS region containing the existing NovaCart server."
  type        = string
  default     = "us-east-1"
}

variable "instance_id" {
  description = "Existing production EC2 instance to adopt."
  type        = string
  default     = "i-07e8fed3fc80b6911"
}

variable "vpc_id" {
  description = "Existing project VPC."
  type        = string
  default     = "vpc-00f3fdc90465bb61f"
}

variable "subnet_id" {
  description = "Existing public subnet in us-east-1b."
  type        = string
  default     = "subnet-0cb4e3531880dc320"
}

variable "security_group_id" {
  description = "Existing Project security group."
  type        = string
  default     = "sg-09e48968c94d56b63"
}

variable "internet_gateway_id" {
  description = "Existing project Internet Gateway."
  type        = string
  default     = "igw-0fb3ecbb161f5098f"
}

variable "route_table_id" {
  description = "Existing public route table."
  type        = string
  default     = "rtb-0c3e91f1da581bf58"
}
