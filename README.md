# Linux Security Monitor

[![CI](https://github.com/nextking12/security_monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/nextking12/security_monitor/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A Linux security monitoring tool I'm building in public, one milestone at a time, to learn systems programming, cloud security, and infrastructure-as-code.

## Current status: Milestone 2

The tool runs `ss -tulpn` on the local machine and parses the listening network ports into structured JSON:

```console
$ uv run security-monitor
[
  {
    "protocol": "tcp",
    "state": "LISTEN",
    "address": "0.0.0.0",
    "port": 22,
    "process": null,
    "pid": null
  },
  ...
]
```

## Requirements

- Linux with `iproute2` installed (provides the `ss` command)
- [uv](https://docs.astral.sh/uv/)
- Python 3.14+

## Usage

```bash
uv sync
uv run security-monitor
```

Or run the module directly:

```bash
uv run python src/security_monitor/main.py
```

## Cloud Lab (OpenTofu + AWS)

The [`infra/`](infra/README.md) directory provisions a minimal, hardened AWS lab environment that runs `security-monitor` on boot and uploads JSON snapshots to S3:

- **EC2** (`t3.micro`, Amazon Linux 2023) with **IMDSv2 enforced**
- **Security Group** with **zero inbound ports open** (managed via AWS SSM instead of exposing SSH)
- **IAM Role** with least-privilege `s3:PutObject` scoped to `snapshots/*` (no hardcoded keys)
- **Private S3 bucket** with public access blocked and clean `tofu destroy` teardown

See [`infra/README.md`](infra/README.md) for deployment and teardown instructions.

## Development

Run the test suite:

```bash
uv run pytest
```

## Roadmap

The project is developed milestone by milestone. Where it's headed:

- [x] **Milestone 1** — Call `ss` from Python and report listening ports
- [x] **Milestone 2** — Parse raw `ss` output into structured Python data
- [ ] **Milestone 3** — Detection rules (unexpected ports, new listeners, services bound to `0.0.0.0`)
- [ ] **Milestone 4** — Logging and history to spot changes over time
- [ ] **Milestone 5** — Alerting (e.g. notify when a new port starts listening)

## License

[MIT](LICENSE)
