import argparse
import re
import sys

import pyperclip

PAYLOAD_MARKER_PATTERN = re.compile(r"§(.*?)§")


def get_clipboard_content():
    raw = pyperclip.paste()
    if not raw or not raw.strip():
        print("\n[ERROR] The clipboard is empty. Copy a request from Burp before running.")
        sys.exit(1)

    return raw.splitlines()


def parse_request(lines: list[str]) -> dict:

    data = {"method": None, "path": None, "protocol": None, "headers": {}, "body": None}

    request_line_pattern = re.compile(r"^(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS)\s+\S+\s+HTTP/\d")
    if not lines or not request_line_pattern.match(lines[0]):
        print("\nThis not is a request.")
        sys.exit(1)

    parts = lines[0].split()
    data["method"] = parts[0]
    data["path"] = parts[1]
    data["protocol"] = parts[2]

    blank_line_index = None
    for index, line in enumerate(lines[1:], start=1):
        if not line.strip():
            blank_line_index = index
            break

    if blank_line_index is None:
        blank_line_index = len(lines)

    # name-without-spaces: value
    header_pattern = re.compile(r"^[A-Za-z0-9-]+:\s?.*$")

    for line in lines[1:blank_line_index]:
        if not line.strip():
            continue

        if not header_pattern.match(line):
            print(
                f"\n[WARNING] Line does not look like a header: {line!r}\n"
                "This may mean the body is glued to the headers "
                "(missing blank line between them)."
            )
            continue

        name, sep, value = line.partition(":")
        data["headers"][name.strip()] = value.strip()

    body_lines = lines[blank_line_index + 1 :]
    data["body"] = "\n".join(body_lines).strip() or None

    return data


def build_base_url(data: dict, use_http: bool) -> str:
    host = data["headers"].get("Host")
    if not host:
        print("\n[ERROR] No Host header found in the request. Cannot build target URL.")
        sys.exit(1)

    scheme = "http" if use_http else "https"
    return f"{scheme}://{host}"


def count_payload_markers(data: dict) -> int:
    texts = []

    texts.append(data["path"] or "")
    texts.append(data["body"] or "")
    texts.append("\n".join(data["headers"].values()))

    return sum(len(PAYLOAD_MARKER_PATTERN.findall(text)) for text in texts)


def sniper(url: str, data: dict, args):
    raise NotImplementedError("sniper mode not implemented yet")


def cluster_bomb(url: str, data: dict, args):
    raise NotImplementedError("cluster-bomb mode not implemented yet")


def battering_ram(url: str, data: dict, args):
    raise NotImplementedError("battering-ram mode not implemented yet")


def pitchfork(url: str, data: dict, args):
    raise NotImplementedError("pitchfork mode not implemented yet")


ATTACK_MODES = {
    "sniper": sniper,
    "cluster-bomb": cluster_bomb,
    "battering-ram": battering_ram,
    "pitchfork": pitchfork,
}


def attack_mode(marker_count: int, forced_mode: str | None) -> str:
    if marker_count == 0:
        print("[ERROR] No payload marker (§...§) found.")
        sys.exit(1)
    if forced_mode:
        return forced_mode
    return "sniper" if marker_count == 1 else "cluster-bomb"


def main():
    parser = argparse.ArgumentParser(
        description="Replay and fuzz HTTP requests copied from Burp Suite."
    )
    parser.add_argument(
        "-w", "--wordlist", help="Path to the payload wordlist (one value per line)."
    )
    parser.add_argument(
        "-c", "--concurrency", type=int, default=10, help="Max concurrent requests (default: 10)."
    )
    parser.add_argument(
        "--http", action="store_true", help="Force plain HTTP instead of the default HTTPS."
    )
    parser.add_argument(
        "--mode",
        choices=["sniper", "battering-ram", "pitchfork", "cluster-bomb"],
        default=None,
        help="Force a specific attack mode, overriding automatic detection based on marker count.",
    )
    args = parser.parse_args()

    lines = get_clipboard_content()
    data = parse_request(lines)

    url = build_base_url(data, args.http)
    marker_count = count_payload_markers(data)

    mode = attack_mode(marker_count, args.mode)
    ATTACK_MODES[mode](url, data, args)


if __name__ == "__main__":
    main()
