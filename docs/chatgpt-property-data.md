# Property sale evidence for ChatGPT

NWCA Property Comps supplies recorded property sales and area statistics across 16 configured markets. Use it to ground a property research answer in dated sale evidence, rather than treating a model's estimate as a recorded transaction.

## Try the data now, without an API connection

1. [Download the free England-and-Wales sample JSON](https://api.nwc-advisory.com/tutorials/uk-sold-prices-sample.json) or inspect it in the [browser demo](https://api.nwc-advisory.com/tutorials/property-agent-demo.html).
2. Attach the JSON file in a ChatGPT conversation that supports file uploads.
3. Ask:

> Summarize only the property-sale evidence in this file. State that it is a static sample. Preserve the source currency and sale dates, distinguish missing fields from zero, and explain why these rows cannot establish a market-wide value. Do not search for or invent additional sales.

This evaluates data handling using an uploaded sample. It does not connect ChatGPT to a live API. The sample is intentionally small and does not establish current market prices.

## Live tool access and public availability

NWCA's current general MCP endpoint is `https://api.nwc-advisory.com/mcp`. It has four tools for market discovery, coverage, comparable sales and area statistics. Live data requires the caller's RapidAPI subscription and custom `x-rapidapi-key` header.

**A public ChatGPT directory listing is not yet available for this general connector.** Do not assume a private developer connection, a Glama listing or an MCP Registry entry makes a tool available to other ChatGPT users. The current API-key endpoint is not a drop-in OAuth connection for ChatGPT's public remote-plugin flow. Never paste credentials into chat or append them to a URL.

Developers can use the [runnable agent integration tutorial](https://api.nwc-advisory.com/tutorials/agent-integration.html), [Postman starter](https://api.nwc-advisory.com/tutorials/nwca-property-starter.postman_collection.json) or [Claude Code plugin](https://api.nwc-advisory.com/tutorials/claude-property-data.html) while public ChatGPT distribution is being prepared.

## What the API can answer

- Recorded sales near a confirmed England and Wales postcode.
- Recorded sale evidence in Dubai Marina for a specified period.
- Singapore HDB resale evidence within supported location queries.
- Area statistics for supported local US markets, with source coverage checked first.

It does not provide live property listings, rental listings, mortgage decisions, certified appraisals or guaranteed investment returns. US coverage is not nationwide, and England and Wales is not every UK nation. Source freshness and available fields differ by market.

## Pricing and support

Live MCP data calls consume the customer's [RapidAPI plan](https://rapidapi.com/NWCA/api/property-comparable-sales/pricing). A separate [pay-per-request API](https://api.nwc-advisory.com/x402-endpoints.md) charges 0.01 USDC per successful standard request and 5 USDC per PDF report. The sample workflow above makes no purchase.

[API documentation](https://api.nwc-advisory.com/docs) · [Support](https://github.com/Tianning-lab/property-comps-mcp-server/issues) · [Integration source](https://github.com/Tianning-lab/property-comps-mcp-server)
