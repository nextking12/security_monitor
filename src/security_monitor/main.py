import subprocess


def get_listening_ports() -> str:
    result = subprocess.run(
        ["ss", "-tulpn"],
        capture_output=True,
        text=True,
        check=True,
    )

    return result.stdout


def main() -> None:
    output = get_listening_ports()
    print(output)


if __name__ == "__main__":
    main()