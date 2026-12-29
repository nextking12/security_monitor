output "instance_id" {
  description = "EC2 instance ID of the monitored Linux host."
  value       = aws_instance.monitor_host.id
}

output "snapshots_bucket" {
  description = "S3 bucket receiving security-monitor JSON snapshots."
  value       = aws_s3_bucket.snapshots.id
}

output "list_snapshots_command" {
  description = "Command to list uploaded snapshots in S3."
  value       = "aws s3 ls s3://${aws_s3_bucket.snapshots.id}/snapshots/"
}

output "ssm_connect_command" {
  description = "Command to open a shell on the EC2 instance via SSM (no SSH key needed)."
  value       = "aws ssm start-session --target ${aws_instance.monitor_host.id} --region ${var.aws_region}"
}
