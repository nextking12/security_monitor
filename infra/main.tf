data "aws_caller_identity" "current" {}

data "aws_vpc" "default" {
  default = true
}

data "aws_ami" "al2023" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-x86_64"]
  }

  filter {
    name   = "architecture"
    values = ["x86_64"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

# -----------------------------------------------------------------------------
# S3 bucket for storing JSON port snapshots
# -----------------------------------------------------------------------------
resource "aws_s3_bucket" "snapshots" {
  bucket        = "${var.project_name}-snapshots-${data.aws_caller_identity.current.account_id}-${var.aws_region}"
  force_destroy = true
}

resource "aws_s3_bucket_public_access_block" "snapshots" {
  bucket = aws_s3_bucket.snapshots.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# -----------------------------------------------------------------------------
# Least-privilege IAM role for the EC2 instance (no hardcoded AWS keys)
# -----------------------------------------------------------------------------
resource "aws_iam_role" "monitor_host" {
  name = "${var.project_name}-host-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect    = "Allow"
        Principal = { Service = "ec2.amazonaws.com" }
        Action    = "sts:AssumeRole"
      }
    ]
  })
}

# Allow the instance to upload snapshots ONLY to the snapshots/ prefix.
resource "aws_iam_role_policy" "s3_upload" {
  name = "${var.project_name}-s3-upload"
  role = aws_iam_role.monitor_host.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["s3:PutObject"]
        Resource = "${aws_s3_bucket.snapshots.arn}/snapshots/*"
      }
    ]
  })
}

# Allow interactive shell access via AWS Systems Manager (SSM) without opening SSH port 22.
resource "aws_iam_role_policy_attachment" "ssm_core" {
  role       = aws_iam_role.monitor_host.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "monitor_host" {
  name = "${var.project_name}-host-profile"
  role = aws_iam_role.monitor_host.name
}

# -----------------------------------------------------------------------------
# Security Group: zero inbound ports open; outbound allowed for installs & AWS APIs
# -----------------------------------------------------------------------------
resource "aws_security_group" "monitor_host" {
  name        = "${var.project_name}-host-sg"
  description = "No inbound access; outbound allowed for package installs and S3/SSM."
  vpc_id      = data.aws_vpc.default.id
}

resource "aws_vpc_security_group_egress_rule" "all_outbound" {
  security_group_id = aws_security_group.monitor_host.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}

# -----------------------------------------------------------------------------
# EC2 instance running security-monitor on boot
# -----------------------------------------------------------------------------
resource "aws_instance" "monitor_host" {
  ami                         = data.aws_ami.al2023.id
  instance_type               = var.instance_type
  iam_instance_profile        = aws_iam_instance_profile.monitor_host.name
  vpc_security_group_ids      = [aws_security_group.monitor_host.id]
  associate_public_ip_address = true

  metadata_options {
    http_tokens = "required" # Enforce IMDSv2
  }

  user_data = templatefile("${path.module}/user_data.sh", {
    bucket_name = aws_s3_bucket.snapshots.id
    repo_url    = var.repo_url
  })

  tags = {
    Name = "${var.project_name}-host"
  }
}
