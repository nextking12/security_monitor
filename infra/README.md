# Infrastructure (OpenTofu + AWS)

Provisions a minimal, free-tier-friendly AWS lab environment that runs `security-monitor` on an EC2 Linux host and uploads its JSON output to S3.

## What this creates
- **EC2 instance** (`t3.micro`, Amazon Linux 2023, IMDSv2 enforced) that installs `uv`, clones this repo, runs `security-monitor`, and uploads a JSON snapshot on boot.
- **S3 bucket** (private, public access blocked, `force_destroy = true` for clean teardown) storing snapshots under `snapshots/`.
- **IAM Role & Instance Profile** with least-privilege `s3:PutObject` to `snapshots/*` plus SSM access (no hardcoded AWS keys).
- **Security Group** with **zero inbound ports open** (connect via AWS SSM instead of exposing SSH port 22).

## Prerequisites (Fedora)

```bash
sudo dnf install -y awscli2 opentofu
aws configure
```

Confirm your AWS identity works:

```bash
aws sts get-caller-identity
```

## Usage

Run all `tofu` commands from inside `infra/`:

```bash
cd infra
tofu init
tofu plan
tofu apply
```

Wait ~1–2 minutes for the instance to boot and run `user_data.sh`, then check S3 for your snapshot:

```bash
aws s3 ls "s3://$(tofu output -raw snapshots_bucket)/snapshots/"
```

Download and view a snapshot:

```bash
aws s3 cp "s3://$(tofu output -raw snapshots_bucket)/snapshots/<filename>.json" -
```

## Tear down (avoid ongoing charges)

```bash
tofu destroy
```
