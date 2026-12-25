import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx
from mcp.server.fastmcp.exceptions import ToolError
import mcp_server as server


class EvidenceTests(unittest.IsolatedAsyncioTestCase):
    async def request_with(self, response, action):
        seen = []
        def handler(request):
            seen.append(request)
            return response
        real_client = httpx.AsyncClient
        def client(**kwargs):
            return real_client(transport=httpx.MockTransport(handler), **kwargs)
        with patch.dict(os.environ, {"RAPIDAPI_KEY": "test-secret"}), patch.object(server.httpx, "AsyncClient", client):
            result = await action()
        return result, seen

    async def test_dubai_evidence_is_lossless(self):
        data = {"results": [{"actual_worth": 900000, "procedure_area": None}],
                "statistics": {"scope": "returned_rows"}, "truncated": True,
                "_meta": {"currency": "AED", "data_through": "2026-12-24"}}
        result, seen = await self.request_with(httpx.Response(200, json=data),
            lambda: server.search_property_comps("Dubai Marina", "dxb", None, limit=3))
        self.assertEqual(result, data)
        self.assertEqual(seen[0].url.host, server.HOST)
        self.assertEqual(seen[0].url.params["area_name"], "Dubai Marina")
        self.assertEqual(seen[0].url.params["relax"], "false")
        self.assertEqual(seen[0].headers["x-rapidapi-key"], "test-secret")

    async def test_http_errors_are_tool_errors_without_body_leaks(self):
        for status in (400, 401, 403, 404, 422, 429, 500):
            with self.subTest(status=status), self.assertRaises(ToolError) as error:
                await self.request_with(httpx.Response(status, text="secret body"),
                    lambda: server.get_area_stats("Dubai Marina", "dxb", None))
            self.assertIn(str(status), str(error.exception))
            self.assertNotIn("secret body", str(error.exception))

    async def test_unexpected_payloads_fail(self):
        for response in (httpx.Response(200, text="not JSON"), httpx.Response(200, json=[]),
                         httpx.Response(200, json={"error": "failure"})):
            with self.assertRaises(ToolError):
                await self.request_with(response, lambda: server.get_area_stats("Dubai Marina", "dxb", None))

    async def test_http_never_uses_server_key(self):
        ctx = SimpleNamespace(request_context=SimpleNamespace(request=SimpleNamespace(headers={})))
        with patch.dict(os.environ, {"RAPIDAPI_KEY": "server-secret"}), self.assertRaises(ToolError):
            server.api_key(ctx)
        ctx.request_context.request.headers["x-rapidapi-key"] = "caller-secret"
        self.assertEqual(server.api_key(ctx), "caller-secret")

    async def test_market_catalog_and_taiwan_mapping(self):
        result = await server.list_markets()
        self.assertEqual(len(result["markets"]), 16)
        self.assertEqual(server.query("Taipei", "tw", 12)["city"], "Taipei")
        with self.assertRaises(ToolError):
            server.query(" ", "dxb", 12)


if __name__ == "__main__":
    unittest.main()
