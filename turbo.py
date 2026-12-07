import re
import sys

import pyperclip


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


def main():
    lines = get_clipboard_content()
    data = parse_request(lines)
    print(data)


if __name__ == "__main__":
    main()
