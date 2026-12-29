from security_monitor.main import (
    parse_address_port,
    parse_process,
    parse_ss_line,
    parse_ss_output,
)


def test_parses_plain_ipv4():
    assert parse_address_port("0.0.0.0:22") == ("0.0.0.0", 22)


def test_parses_ipv6_in_brackets():
    assert parse_address_port("[::]:5353") == ("::", 5353)


def test_strips_interface_scope():
    assert parse_address_port("127.0.0.53%lo:53") == ("127.0.0.53", 53)


def test_strips_interface_scope_on_bracketed_ipv6():
    assert parse_address_port("[fe80::1]%wlp0s20f3:3702") == ("fe80::1", 3702)
    assert parse_address_port("[fe80::1%eth0]:3702") == ("fe80::1", 3702)


def test_returns_none_port_for_star():
    assert parse_address_port("0.0.0.0:*") == ("0.0.0.0", None)


def test_returns_none_port_when_no_colon():
    assert parse_address_port("*") == ("*", None)


def test_parses_wildcard_address_with_port():
    assert parse_address_port("*:48427") == ("*", 48427)


def test_parses_process_name_and_pid():
    assert parse_process('users:(("wsdd",pid=77706,fd=8))') == ("wsdd", 77706)


def test_returns_none_for_missing_or_unrecognized_process():
    assert parse_process("") == (None, None)
    assert parse_process("unexpected") == (None, None)


def test_parse_ss_line_with_process():
    line = 'tcp   LISTEN 0      512   127.0.0.1:49374   0.0.0.0:*    users:(("opencode",pid=80119,fd=7))'
    assert parse_ss_line(line) == {
        "protocol": "tcp",
        "state": "LISTEN",
        "address": "127.0.0.1",
        "port": 49374,
        "process": "opencode",
        "pid": 80119,
    }


def test_parse_ss_line_without_process():
    line = "tcp   LISTEN 0      128   0.0.0.0:22   0.0.0.0:*"
    assert parse_ss_line(line) == {
        "protocol": "tcp",
        "state": "LISTEN",
        "address": "0.0.0.0",
        "port": 22,
        "process": None,
        "pid": None,
    }


def test_parse_ss_line_skips_header_blank_and_malformed():
    assert parse_ss_line("Netid State  Recv-Q Send-Q Local Address:Port Peer Address:Port Process") is None
    assert parse_ss_line("   ") is None
    assert parse_ss_line("tcp LISTEN only-three-fields") is None


def test_parse_ss_output_parses_multiple_lines():
    sample = "\n".join(
        [
            "Netid State  Recv-Q Send-Q Local Address:Port  Peer Address:PortProcess",
            'udp   UNCONN 0      0      [fe80::1]%wlp0s20f3:3702  [::]:*  users:(("wsdd",pid=77706,fd=12))',
            "tcp   LISTEN 0      128    [::]:22                   [::]:*",
            "",
        ]
    )
    assert parse_ss_output(sample) == [
        {
            "protocol": "udp",
            "state": "UNCONN",
            "address": "fe80::1",
            "port": 3702,
            "process": "wsdd",
            "pid": 77706,
        },
        {
            "protocol": "tcp",
            "state": "LISTEN",
            "address": "::",
            "port": 22,
            "process": None,
            "pid": None,
        },
    ]
