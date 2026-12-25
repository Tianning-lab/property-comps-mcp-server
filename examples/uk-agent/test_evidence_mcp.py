"""Real stdio MCP smoke test. No wallet, model credentials or paid requests."""
import asyncio
import json
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from uk_evidence_mcp import load_evidence


async def main():
    root = Path(__file__).parent
    path = root / 'uk-sold-prices-sample.json'
    data, digest = load_evidence(path)
    params = StdioServerParameters(command=sys.executable,
        args=[str(root / 'uk_evidence_mcp.py'), '--evidence', str(path)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            assert {t.name for t in tools.tools} == {'evidence_scope', 'recorded_sales'}
            scope = await session.call_tool('evidence_scope', {})
            assert not scope.isError
            scope_data = json.loads(scope.content[0].text)
            assert scope_data['sample_notice'] and scope_data['evidence_sha256'] == digest
            sales = await session.call_tool('recorded_sales', {'postcode': 'sw1a 1aa'})
            assert not sales.isError
            assert json.loads(sales.content[0].text)['evidence'] == data
            mismatch = await session.call_tool('recorded_sales', {'postcode': 'M1 1AA'})
            assert mismatch.isError
    print('PASS: actual MCP initialization, tool discovery, sample disclosure, exact evidence preservation and wrong-postcode rejection')


if __name__ == '__main__':
    asyncio.run(main())
