import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import httpx
from mcp.server.fastmcp.exceptions import ToolError
import mcp_server as server

class RouterAccessTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        Path(self.tmp.name,'glama_router_key').write_text('router-test-only')
        Path(self.tmp.name,'glama_gateway_key').write_text('gateway-test-only')
        self.env=patch.dict(os.environ,{'CREDENTIALS_DIRECTORY':self.tmp.name})
        self.env.start();self.addCleanup(self.env.stop)
    def context(self,token='router-test-only'):
        return SimpleNamespace(request_context=SimpleNamespace(request=SimpleNamespace(headers={'authorization':'Bearer '+token})))
    async def test_rejects_wrong_missing_and_unconfigured_credentials(self):
        for token in ('wrong',''):
            with self.assertRaises(ToolError):
                await server.request_json('/v1/stats',{},self.context(token))
        Path(self.tmp.name,'glama_router_key').unlink()
        with self.assertRaises(ToolError):
            await server.request_json('/v1/stats',{},self.context())
    async def test_caps_and_allowlist_before_upstream(self):
        for path,params in [('/v1/comps',{'limit':26}),('/v1/valuation/pdf',{})]:
            with self.assertRaises(ToolError):
                await server.request_json(path,params,self.context())
    async def test_routes_only_to_local_gateway_and_preserves_evidence(self):
        seen=[];data={'results':[{'actual_worth':123,'sale_date':'2026-01-01'}],'_meta':{'currency':'AED'}}
        def handler(request):
            seen.append(request);return httpx.Response(200,json=data)
        real=httpx.AsyncClient
        with patch.object(server.httpx,'AsyncClient',lambda **kw:real(transport=httpx.MockTransport(handler),**kw)):
            result=await server.request_json('/v1/comps',{'limit':3},self.context())
        self.assertEqual(result,data)
        self.assertEqual(str(seen[0].url),'http://127.0.0.1:8080/v1/comps?limit=3')
        self.assertEqual(seen[0].headers['x-rapidapi-user'],'nwca-glama-router')
        self.assertNotIn('authorization',seen[0].headers)
        self.assertNotIn('x-rapidapi-key',seen[0].headers)
    async def test_rejects_oversized_upstream_output(self):
        real=httpx.AsyncClient
        with patch.object(server.httpx,'AsyncClient',lambda **kw:real(transport=httpx.MockTransport(lambda r:httpx.Response(200,json={'results':[{}]*26})),**kw)):
            with self.assertRaises(ToolError):
                await server.request_json('/v1/comps',{'limit':25},self.context())

    async def test_apify_credential_is_separate_and_limited(self):
        Path(self.tmp.name,'apify_actor_key').write_text('apify-test-only')
        for path, params in [('/v1/stats',{'market':'uk'}),('/v1/comps',{'market':'nyc'}),('/markets',{})]:
            with self.assertRaises(ToolError):
                await server.request_json(path,params,self.context('apify-test-only'))
        seen=[]
        def handler(request):
            seen.append(request)
            return httpx.Response(200,json={'results':[]})
        real=httpx.AsyncClient
        with patch.object(server.httpx,'AsyncClient',lambda **kw:real(transport=httpx.MockTransport(handler),**kw)):
            await server.request_json('/v1/comps',{'market':'uk','limit':3},self.context('apify-test-only'))
        self.assertEqual(seen[0].headers['x-rapidapi-user'],'nwca-apify-actor')
        self.assertNotIn('authorization',seen[0].headers)
        Path(self.tmp.name,'apify_actor_key').unlink()
        with self.assertRaises(ToolError):
            await server.request_json('/v1/comps',{'market':'uk'},self.context('apify-test-only'))

if __name__=='__main__':unittest.main()
