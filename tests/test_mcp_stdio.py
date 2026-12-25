from __future__ import annotations

import io
import json
import unittest
import urllib.error
from unittest import mock

from qc_meteo import cli, mcp_stdio


class _FakeHTTPResponse:
    def __init__(self, body: str, *, status: int = 200, headers: dict[str, str] | None = None):
        self._body = body.encode("utf-8")
        self.status = status
        self.headers = headers or {"Content-Type": "application/json; charset=utf-8"}

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class TestMcpStdioProxy(unittest.TestCase):
    def test_parse_sse_json_messages(self):
        sse = (
            ": keepalive\n\n"
            "event: message\n"
            'data: {"jsonrpc":"2.0","id":1,"result":{"ok":true}}\n\n'
            'data: {"jsonrpc":"2.0","id":2,\n'
            'data: "result":{"n":9}}\n\n'
        )
        msgs = cli._parse_sse_json_messages(sse)
        self.assertEqual(len(msgs), 2)
        self.assertEqual(msgs[0]["id"], 1)
        self.assertEqual(msgs[1]["result"]["n"], 9)

    def test_stdio_handshake_notification_session_and_sse(self):
        captured: list[tuple[str, dict[str, str], dict]] = []

        def fake_urlopen(req, timeout=45):
            payload = json.loads(req.data.decode("utf-8"))
            headers = {k.lower(): v for k, v in req.header_items()}
            captured.append((req.full_url, headers, payload))
            method = payload.get("method")
            if method == "initialize":
                return _FakeHTTPResponse(
                    json.dumps(
                        {
                            "jsonrpc": "2.0",
                            "id": payload["id"],
                            "result": {
                                "protocolVersion": "2025-03-26",
                                "capabilities": {"tools": {"listChanged": False}},
                                "serverInfo": {"name": "qingchuan-meteo-mcp", "version": "1.3.0"},
                            },
                        }
                    ),
                    headers={
                        "Content-Type": "application/json",
                        "Mcp-Session-Id": "sess-123",
                    },
                )
            if method == "notifications/initialized":
                return _FakeHTTPResponse("", status=202, headers={})
            if method == "tools/list":
                sse_body = 'event: message\ndata: {"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"search_china_cities"}]}}\n\n'
                return _FakeHTTPResponse(sse_body, headers={"Content-Type": "text/event-stream"})
            raise AssertionError(f"unexpected method: {method}")

        stdin_data = "\n".join(
            [
                json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "initialize",
                        "params": {"protocolVersion": "2025-06-18", "capabilities": {}},
                    }
                ),
                json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
                json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
                "",
            ]
        )
        out = io.StringIO()
        err = io.StringIO()
        with mock.patch("urllib.request.urlopen", side_effect=fake_urlopen):
            rc = cli.run_mcp_stdio(
                "https://meteo.weishenai.cn/api/mcp",
                token="",
                stdin=io.StringIO(stdin_data),
                stdout=out,
                stderr=err,
            )

        self.assertEqual(rc, 0)
        self.assertEqual(err.getvalue(), "")
        lines = [json.loads(line) for line in out.getvalue().splitlines() if line.strip()]
        # Notification must not produce any stdout message
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[0]["id"], 1)
        self.assertEqual(lines[1]["id"], 2)
        self.assertEqual(lines[1]["result"]["tools"][0]["name"], "search_china_cities")

        # Verify no Authorization header when token is empty, and negotiated version + session propagated
        self.assertNotIn("authorization", captured[0][1])
        self.assertEqual(captured[0][1].get("mcp-protocol-version"), "2025-06-18")
        self.assertEqual(captured[2][1].get("mcp-protocol-version"), "2025-03-26")
        self.assertEqual(captured[2][1].get("mcp-session-id"), "sess-123")

    def test_stdio_passes_bearer_token_and_handles_parse_and_http_errors(self):
        captured_auth: list[str | None] = []

        def fake_urlopen(req, timeout=45):
            headers = {k.lower(): v for k, v in req.header_items()}
            captured_auth.append(headers.get("authorization"))
            raise urllib.error.HTTPError(
                req.full_url,
                401,
                "Unauthorized",
                hdrs={},
                fp=io.BytesIO(b'{"detail":"Invalid API key"}'),
            )

        stdin_data = "not valid json\n" + json.dumps({"jsonrpc": "2.0", "id": 9, "method": "tools/call", "params": {}}) + "\n"
        out = io.StringIO()
        with mock.patch("urllib.request.urlopen", side_effect=fake_urlopen):
            rc = cli.run_mcp_stdio(
                "https://meteo.weishenai.cn/api/mcp",
                token="qc_live_secret",
                stdin=io.StringIO(stdin_data),
                stdout=out,
                stderr=io.StringIO(),
            )

        self.assertEqual(rc, 0)
        self.assertEqual(captured_auth, ["Bearer qc_live_secret"])
        lines = [json.loads(line) for line in out.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[0]["error"]["code"], -32700)
        self.assertEqual(lines[1]["id"], 9)
        self.assertEqual(lines[1]["error"]["code"], -32000)
        self.assertIn("HTTP 401", lines[1]["error"]["message"])

    def test_mcp_stdio_module_resolves_url_and_token(self):
        with mock.patch.object(mcp_stdio, "_load_cfg", return_value={}):
            with mock.patch.object(mcp_stdio, "run_mcp_stdio", return_value=0) as mocked:
                rc = mcp_stdio.main(["--url", "https://example.com/mcp", "--token", "tok123", "--timeout", "15"])
        self.assertEqual(rc, 0)
        mocked.assert_called_once_with("https://example.com/mcp", "tok123", timeout=15)


if __name__ == "__main__":
    unittest.main()
