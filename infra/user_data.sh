#!/bin/bash
set -euo pipefail

# cloud-init runs without HOME set; uv needs HOME for its Python cache.
export HOME=/root

dnf install -y git iproute

curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR="/usr/local/bin" sh

git clone "${repo_url}" /opt/security_monitor
cd /opt/security_monitor

TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
HOST="$(hostname -s)"
OUTPUT_FILE="/tmp/snapshot-$${TIMESTAMP}.json"

/usr/local/bin/uv run security-monitor > "$${OUTPUT_FILE}"
aws s3 cp "$${OUTPUT_FILE}" "s3://${bucket_name}/snapshots/$${HOST}-$${TIMESTAMP}.json"
