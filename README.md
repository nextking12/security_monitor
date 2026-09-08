# Linux Security Monitor

A Linux security monitoring tool I'm building in public, one milestone at a time, to learn systems programming and security concepts.

## Current status: Milestone 1

The tool reports all listening network ports on the local machine by wrapping the Linux `ss -tulpn` command:

```console
$ uv run security-monitor
Netid State  Recv-Q Send-Q Local Address:Port  Peer Address:Port Process
udp   UNCONN 0      0      0.0.0.0:5353       0.0.0.0:*
udp   UNCONN 0      0      127.0.0.54:53      0.0.0.0:*
...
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
- [ ] **Milestone 2** — Parse raw `ss` output into structured Python data
- [ ] **Milestone 3** — Detection rules (unexpected ports, new listeners, services bound to `0.0.0.0`)
- [ ] **Milestone 4** — Logging and history to spot changes over time
- [ ] **Milestone 5** — Alerting (e.g. notify when a new port starts listening)

## License

[MIT](LICENSE)
