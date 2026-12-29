variable "aws_region" {
  description = "AWS region to deploy resources into."
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Base name used for tagging and naming resources."
  type        = string
  default     = "security-monitor"
}

variable "instance_type" {
  description = "EC2 instance type (t3.micro is free-tier eligible in most regions)."
  type        = string
  default     = "t3.micro"
}

variable "repo_url" {
  description = "Git repository URL cloned onto the EC2 instance."
  type        = string
  default     = "https://github.com/nextking12/security_monitor.git"
}
