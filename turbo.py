import asyncio
import pyperclip
import httpx
import time
import sys
import re

def get_clipboard_content():

    raw = pyperclip.paste()
    if not raw or not raw.strip():
        print("\n[ERROR] The clipboard is empty. Copy a request from Burp before running.")
        sys.exit(1)

    return raw.splitlines()


def parse_request(lines: list[str]) -> dict:

    data = {
        "method": None,
        "path": None,
        "protocol": None,
        "headers": {},
        "body": None
    }

    request_line_pattern = re.compile(r"^(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS)\s+\S+\s+HTTP/\d")
    if not request_line_pattern.match(lines[0]):
        print("\nThis not is a request.")
        sys.exit(1)

    parts = lines[0].split()
    data["method"] = parts[0]
    data["path"] = parts[1]
    data["protocol"] = parts[2]

    white_line = None
    for index,line in enumerate(lines[1:]):
        if not line.strip():
            white_line = index+1
            break

    for index,line in enumerate(lines[1:]):
        name, sep, value = line.partition(":")
        if index < white_line and line != "":
            data["headers"][name] = value.strip()
    

    body_lines = lines[white_line+1:]
    data["body"] = "\n".join(body_lines).strip() or None

    return data
        

request_header = get_clipboard_content()

data = parse_request(request_header)
print(data["body"])
