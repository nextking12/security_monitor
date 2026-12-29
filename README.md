# Linux Security Monitor

A Linux security monitoring tool I'm building in public, one milestone at a time, to learn systems programming and security concepts.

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

## Roadmap

The project is developed milestone by milestone. Where it's headed:

- [x] **Milestone 1** — Call `ss` from Python and report listening ports
- [x] **Milestone 2** — Parse raw `ss` output into structured Python data
- [ ] **Milestone 3** — Detection rules (unexpected ports, new listeners, services bound to `0.0.0.0`)
- [ ] **Milestone 4** — Logging and history to spot changes over time
- [ ] **Milestone 5** — Alerting (e.g. notify when a new port starts listening)

## License

[MIT](LICENSE)
