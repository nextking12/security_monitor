import json
import re
import subprocess

_PROCESS_RE = re.compile(r'\("([^"]+)",pid=(\d+)')


def get_listening_ports() -> str:
    result = subprocess.run(
        ["ss", "-tulpn"],
        capture_output=True,
        text=True,
        check=True,
    )

    return result.stdout


def parse_address_port(field: str) -> tuple[str, int | None]:
    """Split an ss address field such as "0.0.0.0:22" or "[::]:5353".

    Returns (address, port). The port is None when the field has no
    port, or the port is not a number (for example "*").
    """
    address, sep, port = field.rpartition(":")

    if not sep:
        # No colon at all, e.g. "*" — nothing to split.
        return field, None

    # IPv6 addresses arrive in brackets: strip them (handles "[::]" and "[fe80::1%eth0]").
    if address.startswith("[") and address.endswith("]"):
        address = address[1:-1]

    # Scoped addresses carry an interface name: "127.0.0.53%lo" or "[fe80::1]%wlp0s20f3".
    address = address.split("%", 1)[0]

    # If the scope was outside brackets, strip the remaining brackets now.
    if address.startswith("[") and address.endswith("]"):
        address = address[1:-1]

    try:
        return address, int(port)
    except ValueError:
        # Port is "*" or something unexpected — keep the address, drop the port.
        return address, None


def parse_process(field: str) -> tuple[str | None, int | None]:
    """Extract (process_name, pid) from an ss Process column.

    Example input: 'users:(("wsdd",pid=77706,fd=8))'
    Returns (None, None) when process info is absent or unrecognized.
    """
    match = _PROCESS_RE.search(field)
    if not match:
        return None, None

    return match.group(1), int(match.group(2))


def parse_ss_line(line: str) -> dict[str, str | int | None] | None:
    """Parse a single non-header line of `ss -tulpn` output.

    Returns None for blank lines, header lines, or malformed lines.
    """
    stripped = line.strip()
    if not stripped or stripped.startswith("Netid"):
        return None

    parts = stripped.split(maxsplit=6)
    if len(parts) < 6:
        return None

    protocol = parts[0]
    state = parts[1]
    local_field = parts[4]
    process_field = parts[6] if len(parts) == 7 else ""

    address, port = parse_address_port(local_field)
    process, pid = parse_process(process_field)

    return {
        "protocol": protocol,
        "state": state,
        "address": address,
        "port": port,
        "process": process,
        "pid": pid,
    }


def parse_ss_output(output: str) -> list[dict[str, str | int | None]]:
    """Parse the full stdout of `ss -tulpn` into a list of listener records."""
    listeners: list[dict[str, str | int | None]] = []
    for line in output.splitlines():
        record = parse_ss_line(line)
        if record is not None:
            listeners.append(record)
    return listeners


def main() -> None:
    output = get_listening_ports()
    listeners = parse_ss_output(output)
    print(json.dumps(listeners, indent=2))


if __name__ == "__main__":
    main()