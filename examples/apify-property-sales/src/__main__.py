import asyncio
import json
import os
from datetime import timedelta
from decimal import Decimal

import httpx
from apify import Actor
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from .core import EVENT, execute

MCP_URL = 'https://api.nwc-advisory.com/mcp'


async def fetch(query):
    token = os.environ.get('NWCA_APIFY_TOKEN', '').strip()
    if not token:
        raise ValueError('Live data access is not configured. Contact NWCA; sample mode is available.')
    try:
        async with asyncio.timeout(50):
            async with httpx.AsyncClient(headers={'Authorization': 'Bearer ' + token}, timeout=35, follow_redirects=False) as client:
                async with streamable_http_client(MCP_URL, http_client=client) as (read, write, _):
                    async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=35)) as session:
                        await session.initialize()
                        result = await session.call_tool('search_property_comps', query)
        if result.isError:
            raise ValueError('Property source rejected the query. Check coverage and inputs, or contact NWCA.')
        if result.structuredContent is not None:
            return result.structuredContent
        texts = [item.text for item in result.content if item.type == 'text']
        if len(texts) != 1:
            raise ValueError('Unexpected property response.')
        return json.loads(texts[0])
    except Exception:
        # Do not dump transport exception groups, headers or provider credentials.
        raise ValueError('Property request failed. No data event was charged; do not retry automatically.') from None


def check_billing():
    manager = Actor.get_charging_manager()
    info = manager.get_pricing_info()
    if not info.is_pay_per_event:
        raise ValueError('Live mode requires configured pay-per-event pricing.')
    if info.per_event_prices.get(EVENT) != Decimal('0.01'):
        raise ValueError('Live mode requires the approved $0.01 successful-query event.')
    if any(price > 0 for name, price in info.per_event_prices.items() if name != EVENT):
        raise ValueError('Unexpected additional event fees. Publisher must correct the pricing configuration.')
    maximum = manager.calculate_max_event_charge_count_within_limit(EVENT)
    if maximum is not None and maximum < 1:
        raise ValueError('Run budget cannot cover one successful query. No source request was made.')


async def emit(envelope, event):
    result = await Actor.push_data(envelope, charged_event_name=event)
    if event and result.charged_count != 1:
        raise ValueError('Data event was not fully charged. Check the run budget and billing status.')


async def main():
    async with Actor:
        await execute(await Actor.get_input(), fetch, emit, check_billing)


if __name__ == '__main__':
    asyncio.run(main())
