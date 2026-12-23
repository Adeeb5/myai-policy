import io
import json
import unittest

from myai_policy import __version__
from myai_policy.mcp import SERVER_NAME, handle_request, serve
from myai_policy.model import load_register


class McpProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.register = load_register()

    def call(self, method, params=None, request_id=1):
        request = {"jsonrpc": "2.0", "method": method}
        if request_id is not None:
            request["id"] = request_id
        if params is not None:
            request["params"] = params
        return handle_request(self.register, request)

    def tool_payload(self, response):
        self.assertNotIn("error", response)
        result = response["result"]
        self.assertFalse(result["isError"])
        self.assertEqual(result["content"][0]["type"], "text")
        return json.loads(result["content"][0]["text"])

    def test_initialize(self):
        response = self.call("initialize", {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}})
        result = response["result"]
        self.assertEqual(result["protocolVersion"], "2025-03-26")
        self.assertEqual(result["serverInfo"], {"name": SERVER_NAME, "version": __version__})
        self.assertIn("tools", result["capabilities"])
        self.assertIn("not legal advice", result["instructions"].lower())

    def test_initialize_default_protocol(self):
        response = self.call("initialize", {})
        self.assertEqual(response["result"]["protocolVersion"], "2024-11-05")

    def test_initialized_notification_has_no_response(self):
        request = {"jsonrpc": "2.0", "method": "notifications/initialized"}
        self.assertIsNone(handle_request(self.register, request))

    def test_ping(self):
        self.assertEqual(self.call("ping")["result"], {})

    def test_tools_list_schema_matches_register(self):
        response = self.call("tools/list")
        tools = {tool["name"]: tool for tool in response["result"]["tools"]}
        self.assertEqual(
            set(tools),
            {"search_instruments", "get_instrument", "build_checklist", "list_triggers"},
        )
        checklist = tools["build_checklist"]["inputSchema"]["properties"]
        self.assertEqual(set(checklist["profile"]["enum"]), set(self.register["profiles"]))
        self.assertEqual(set(checklist["triggers"]["items"]["enum"]), set(self.register["triggers"]))
        self.assertFalse(tools["get_instrument"]["inputSchema"]["additionalProperties"])

    def test_search_instruments_tool(self):
        response = self.call("tools/call", {"name": "search_instruments", "arguments": {"query": "DPO"}})
        payload = self.tool_payload(response)
        self.assertEqual(payload["as_of"], "2026-12-23")
        self.assertGreaterEqual(payload["count"], 1)
        self.assertIn("pdpa-dpo-guideline-2025", {item["id"] for item in payload["instruments"]})

    def test_search_instruments_rejects_unknown_argument(self):
        response = self.call("tools/call", {"name": "search_instruments", "arguments": {"bogus": 1}})
        self.assertEqual(response["error"]["code"], -32602)

    def test_get_instrument_tool(self):
        response = self.call("tools/call", {"name": "get_instrument", "arguments": {"id": "pdpa-2010"}})
        payload = self.tool_payload(response)
        self.assertEqual(payload["id"], "pdpa-2010")
        self.assertTrue(payload["sources"])

    def test_get_instrument_unknown_is_tool_error(self):
        response = self.call("tools/call", {"name": "get_instrument", "arguments": {"id": "missing"}})
        result = response["result"]
        self.assertTrue(result["isError"])
        self.assertIn("unknown instrument id", result["content"][0]["text"])

    def test_build_checklist_tool(self):
        response = self.call(
            "tools/call",
            {"name": "build_checklist", "arguments": {"profile": "fintech", "triggers": ["automated_decisions"]}},
        )
        payload = self.tool_payload(response)
        self.assertIn("automated_decisions", payload["triggers"])
        self.assertIn("pdpa-admp", {item["id"] for item in payload["recommended"]})
        self.assertIn("not legal advice", payload["disclaimer"].lower())

    def test_build_checklist_requires_a_selection(self):
        response = self.call("tools/call", {"name": "build_checklist", "arguments": {}})
        self.assertEqual(response["error"]["code"], -32602)
        self.assertIn("provide 'profile'", response["error"]["message"])

    def test_build_checklist_rejects_bad_trigger_type(self):
        response = self.call("tools/call", {"name": "build_checklist", "arguments": {"profile": "startup", "triggers": "financial"}})
        self.assertEqual(response["error"]["code"], -32602)

    def test_list_triggers_tool(self):
        response = self.call("tools/call", {"name": "list_triggers", "arguments": {}})
        payload = self.tool_payload(response)
        self.assertEqual(payload["profiles"], self.register["profiles"])
        self.assertEqual(payload["triggers"], self.register["triggers"])

    def test_unknown_tool_and_method(self):
        response = self.call("tools/call", {"name": "does_not_exist", "arguments": {}})
        self.assertEqual(response["error"]["code"], -32602)
        response = self.call("no/such/method")
        self.assertEqual(response["error"]["code"], -32601)
        response = handle_request(self.register, {"id": 1})
        self.assertEqual(response["error"]["code"], -32600)

    def test_resources_and_prompts_list(self):
        self.assertEqual(self.call("resources/list")["result"], {"resources": []})
        self.assertEqual(self.call("prompts/list")["result"], {"prompts": []})

    def test_serve_newline_framing(self):
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "get_instrument", "arguments": {"id": "pdpa-2010"}}},
        ]
        stdin = io.StringIO("\n".join(json.dumps(item) for item in requests) + "\n\nnot-json\n")
        stdout = io.StringIO()
        self.assertEqual(serve(self.register, stdin=stdin, stdout=stdout), 0)
        lines = [json.loads(line) for line in stdout.getvalue().splitlines()]
        self.assertEqual(len(lines), 4)
        self.assertEqual([line.get("id") for line in lines], [1, 2, 3, None])
        self.assertEqual(lines[-1]["error"]["code"], -32700)
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "myai-policy")


if __name__ == "__main__":
    unittest.main()
