# Property comparable sales in Claude Code

Use NWCA Property Comps to retrieve recorded property sales, check source coverage and summarize an area. The four MCP tools support 16 configured markets, including England and Wales sold prices, Dubai recorded sales, Singapore HDB resale and supported local US datasets.

## Install the Claude Code plugin

You need a current Claude Code client and your own [Property Comparable Sales RapidAPI subscription](https://rapidapi.com/NWCA/api/property-comparable-sales/pricing). In Claude Code, run:

```text
/plugin marketplace add Tianning-lab/property-comps-mcp-server
/plugin install nwca-property-comps@nwca-property-tools
```

Enter your RapidAPI key in the plugin's **sensitive configuration field**, never in chat, a URL or a repository. Restart the session if the tools do not appear. Check the plugin configuration for `rapidapi_key` if live data returns an authentication error.

This installs from the publisher's GitHub marketplace. It does not mean Anthropic has approved or listed the plugin in its official directory.

## Ask a useful first question

> Find three recorded property sales in Dubai Marina over the last 24 months. Check source coverage first, then show dates, original prices and currency. Explain missing fields and sample limits.

Other supported questions:

- Which property markets do you support, and what location field does each need?
- Find sold-price evidence for the England and Wales postcode I provide. Check how recent the source is first.
- Show area statistics for a supported US ZIP code, with the sample scope and original currency.

For an ambiguous location, the assistant should clarify before querying. An area statistic is not a certified valuation of a particular home.

## Four tools and billing

| Tool | Purpose |
| --- | --- |
| `list_markets` | Free configuration discovery; no upstream data call |
| `get_property_coverage` | Retrieve source catalog metadata using your RapidAPI allowance |
| `search_property_comps` | Search recorded comparable sales with explicit market and location |
| `get_area_stats` | Retrieve an area/period summary, preserving its population scope |

Live data tools use your RapidAPI plan. This plugin does not make USDC payments or buy PDF reports. The separate [x402 API](https://api.nwc-advisory.com/x402-endpoints.md) has different billing: standard successful requests cost 0.01 USDC; PDF reports cost 5 USDC.

## Claude web, mobile and the official directory

This installation path is for **Claude Code**. The shared live MCP endpoint currently uses a custom RapidAPI header. It is not yet a ready-to-connect OAuth service for Claude web or a published official Claude directory connector. Do not put an API key in its URL to work around that distinction.

For immediate no-account evaluation, [open the static browser demo](https://api.nwc-advisory.com/tutorials/property-agent-demo.html). The [agent integration tutorial](https://api.nwc-advisory.com/tutorials/agent-integration.html) includes a local MCP example.

## Evidence boundaries

UK means England and Wales; Singapore means HDB resale; US coverage is local rather than nationwide. Coverage and freshness vary. Returned records are historical evidence, not live listings, rental offers or certified appraisals. Preserve currency, units, dates, missing values and truncation. Small samples do not represent an entire market.

[Source and setup](https://github.com/Tianning-lab/property-comps-mcp-server/tree/master/plugins/nwca-property-comps) · [Support](https://github.com/Tianning-lab/property-comps-mcp-server/issues) · [ChatGPT guide](https://api.nwc-advisory.com/tutorials/chatgpt-property-data.html)
