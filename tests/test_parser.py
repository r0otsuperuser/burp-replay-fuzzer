# tests/test_parser.py
import pytest

from turbo import parse_request


def test_get_request_no_body():
    lines = [
        "GET /api/users HTTP/1.1",
        "Host: example.com",
        "User-Agent: test-agent",
        "",
    ]
    data = parse_request(lines)
    assert data["method"] == "GET"
    assert data["path"] == "/api/users"
    assert data["protocol"] == "HTTP/1.1"
    assert data["headers"]["Host"] == "example.com"
    assert data["body"] is None


def test_post_request_with_body():
    lines = [
        "POST /api/login HTTP/1.1",
        "Host: example.com",
        "Content-Type: application/json",
        "Content-Length: 29",
        "",
        '{"user":"admin","pass":"123"}',
    ]
    data = parse_request(lines)
    assert data["method"] == "POST"
    assert data["headers"]["Content-Type"] == "application/json"
    assert data["body"] == '{"user":"admin","pass":"123"}'


def test_missing_blank_line_no_crash():
    # Body grudado nos headers, sem linha em branco
    lines = [
        "POST /api/login HTTP/1.1",
        "Host: example.com",
        '{"user":"admin","pass":"123"}',
    ]
    data = parse_request(lines)  # não deve lançar exceção
    assert data["method"] == "POST"
    assert data["body"] is None  # tudo foi tratado como header malformado


def test_malformed_header_line_is_skipped(capsys):
    lines = [
        "POST /api/login HTTP/1.1",
        "Host: example.com",
        "this is not a header",
        "Content-Type: application/json",
        "",
        "body content",
    ]
    data = parse_request(lines)
    captured = capsys.readouterr()
    assert "WARNING" in captured.out
    assert data["headers"]["Content-Type"] == "application/json"
    assert "this is not a header" not in data["headers"]


def test_invalid_request_line_exits():
    lines = ["not a valid request line"]
    with pytest.raises(SystemExit) as exc_info:
        parse_request(lines)
    assert exc_info.value.code == 1


def test_empty_lines_exits():
    with pytest.raises(SystemExit) as exc_info:
        parse_request([])
    assert exc_info.value.code == 1
