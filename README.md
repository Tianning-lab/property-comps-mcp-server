# Property Comparable Sales MCP

Recorded property-sale evidence for AI agents across 16 configured markets. Retrieve comparable transactions and area statistics while preserving source prices, currencies, dates, missing fields and response scope. Historical evidence, not live listings or a certified appraisal.

## Try it without an account

**[Two runnable agent workflows: property evidence and US economic research](https://api.nwc-advisory.com/tutorials/agent-workflows.html)** — bundled free samples, local MCP, source-preserving agent instructions, and an explicit one-request upgrade to your own RapidAPI subscription. [Source](examples/agent-workflows/README.md).

**Claude Code:** [Install the property research plugin](plugins/nwca-property-comps/README.md) from this repository's marketplace. It uses your own RapidAPI key in a sensitive client configuration field. See the [Claude guide](https://api.nwc-advisory.com/tutorials/claude-property-data.html).

**ChatGPT:** [Try the sample-file workflow and check live-connector availability](https://api.nwc-advisory.com/tutorials/chatgpt-property-data.html). A private developer connection or third-party directory listing does not imply public ChatGPT directory availability.

**Postman users:** [Import the six-request starter collection](examples/postman/README.md) to inspect the free sample, market schemas and unpaid quote, then use your own RapidAPI key for UK or Dubai queries.

**[Open the free browser demo](https://api.nwc-advisory.com/tutorials/property-agent-demo.html?utm_source=github&utm_medium=repository&utm_campaign=developer_launch)** · **[Download the MCP starter](https://api.nwc-advisory.com/tutorials/uk-agent-starter.zip)** · **[Integration walkthrough](https://api.nwc-advisory.com/tutorials/agent-integration.html)**

The demo uses a clearly labelled static England-and-Wales sample. It needs no wallet, subscription or model API key. For a real local MCP protocol test after cloning this repository:

```sh
python -m pip install -r examples/uk-agent/requirements-mcp.txt
python examples/uk-agent/test_evidence_mcp.py
```

See [the runnable example](examples/uk-agent/README.md) to connect the tools to your agent. The local example reads one owner-selected evidence file; it never buys data or performs live searches.

| Integration | Best for | Billing |
| --- | --- | --- |
| Local sample MCP | Free evaluation and evidence-handling tests | Free static sample |
| x402 client + local evidence MCP | Buying a snapshot, then reusing it in an agent | 0.01 USDC per successful data request on Base |
| Hosted or local RapidAPI MCP below | Agent-selected locations and live API queries | Your RapidAPI plan |
| [Glama Router](https://glama.ai/router/sellers/property-comparable-sale) | Agent calls to comparable sales and area statistics | USD 0.01 per successful call |

The x402 client and tutorial are separate from the RapidAPI MCP server. PDF reports cost **5 USDC** and are never purchased by the sample tool. UK coverage means England and Wales; Singapore coverage means HDB resale. Other markets have their own boundaries and source freshness.

Building an integration? [Describe your use case or blocker](https://github.com/Tianning-lab/property-comps-mcp-server/issues/new?template=integration-feedback.yml), without credentials or customer data.

**Remote MCP:** `https://api.nwc-advisory.com/mcp` (Streamable HTTP)

**Subscription:** [Property Comparable Sales on RapidAPI](https://rapidapi.com/NWCA/api/property-comparable-sales/pricing)

**Source:** [New Way Capital Advisory](https://nwc-advisory.com) · [API reference](https://api.nwc-advisory.com/docs)

## Authentication and billing

**Glama Router:** `search_property_comps` and `get_area_stats` are on sale at **USD 0.01 per successful call**. Comparable-sales calls support up to **25 records**. Buyers use Glama Router's account and billing flow; they do not need a RapidAPI subscription for that route. The dedicated server credential is managed by the publisher and Glama, never distributed to buyers. PDF reports are not offered through these two tools. Market discovery remains available without charge directly through `list_markets`.

Subscribe to the API on RapidAPI. Data calls require **your own** RapidAPI key and consume your plan's allowance. Remote clients send `x-rapidapi-key`; local stdio clients set `RAPIDAPI_KEY`. Never put a real key in a repository, prompt, shared config, or URL.

Protocol discovery and `list_markets` do not require a key. Data tools fail with `isError=true` when authentication, validation or upstream requests fail. This is custom API-key authentication, not an OAuth connector. Use a client supporting custom HTTP headers or the local stdio option.

## Connect remotely

Configure your MCP client's Streamable HTTP connection with:

```json
{
  "url": "https://api.nwc-advisory.com/mcp",
  "headers": {"x-rapidapi-key": "YOUR_RAPIDAPI_KEY"}
}
```

The enclosing configuration format depends on your client. Store the key using that client's secret mechanism. The endpoint does not use a shared provider subscription.

## Run locally with stdio

Requires Python 3.10 or later.

```sh
git clone https://github.com/Tianning-lab/property-comps-mcp-server.git
cd property-comps-mcp-server
python -m venv .venv
# Activate the environment for your shell, then:
python -m pip install .
```

Set `RAPIDAPI_KEY` in the environment used to launch the server. Start with:

```sh
python mcp_server.py
```

Desktop clients can launch Python with the absolute path to `mcp_server.py` as its argument and supply `RAPIDAPI_KEY` through their environment configuration. Python's stdout is reserved for MCP protocol messages.

## Tools

| Tool | Purpose | Upstream requests |
|---|---|---|
| `list_markets` | Configured coverage, location fields, currencies and examples | 0 |
| `get_property_coverage` | Fetch current `/markets` catalog metadata for one market, including freshness when present | 1 |
| `search_property_comps` | Retrieve recorded sales for explicit market and location | 1 |
| `get_area_stats` | Retrieve location/period statistics with original scope and fields | 1 |

The coverage tool uses `/markets`: `/v1/coverage` was not exposed through RapidAPI in the December 25, 2026 test. Catalog counts may be approximate, and some markets lack freshness metadata. Inspect the returned records and `_meta` rather than inferring freshness.

## First agent workflow

1. Call `list_markets` to choose a supported market and location field.
2. Call `get_property_coverage` with `{"market":"dxb"}`.
3. Call `search_property_comps` with:

```json
{"market":"dxb","location":"Dubai Marina","months":24,"limit":3}
```

4. Preserve `actual_worth`, `sale_date`, `_meta.currency`, `area_resolution`, `total_matching`, `truncated`, and `statistics.scope` when present. `actual_worth` is the Dubai price field; do not substitute zero because a generic `price` field is absent.
5. For an area summary, call `get_area_stats` with the same market, location and period. That tool does not accept all comparable-sales filters; disclose population differences.

Useful agent requests:

- Find recorded apartment sales in Dubai Marina over the last 24 months.
- Retrieve historical sale evidence near a confirmed England and Wales postcode.
- Check whether Connecticut has sufficiently recent records before searching.
- Retrieve HDB resale evidence for a supported Singapore postal code.

## Coverage boundaries

| Code | Coverage |
|---|---|
| uk | England and Wales; not all UK nations |
| fr | France DVF, excluding 57, 67, 68 and 976 |
| sg | Singapore HDB resale |
| dxb | Dubai emirate |
| ie | Republic of Ireland residential |
| tw | Taiwan |
| nyc | New York City |
| chi | Cook County |
| mia | Miami-Dade County |
| phl | Philadelphia |
| ct | Connecticut |
| dc | Washington DC |
| sea | King County |
| phx | Maricopa County |
| den | Denver County |
| pit | Allegheny County |

Market must be explicit: postal codes can be ambiguous. Source availability and field completeness vary. Connecticut and Ireland can require longer look-back windows; consult the catalog's `data_through`, `example_months` and notes where supplied.

The search tool sets `relax=false` and caps requests at 50 rows. Do not equate a small returned sample with a market-wide statistic. Do not compare raw amounts across currencies or mix square feet and square metres. Missing values remain missing.

## Version 2 migration

Version 1 called legacy unauthenticated backend URLs; Dubai data calls returned 403 in testing. Version 2 routes data requests through the caller's subscribed RapidAPI host, requires an explicit market, and returns structured original JSON instead of formatted prose. Existing clients must supply a key and market.

RapidAPI also operates a separate MCP endpoint. Its Dubai search succeeded in testing, but errors were not marked `isError=true`, and its schemas listed fewer markets than the gateway. This repository's endpoint provides explicit validation and error behavior.

## Development and deployment

```sh
python -m unittest -v test_mcp_server.py
python mcp_server.py --transport streamable-http
```

HTTP listens on loopback port 8197 by default (`MCP_PORT` overrides it). Deploy behind HTTPS. Tool calls forward only the requesting client's key to the fixed RapidAPI host. `/health` reports process health, not upstream data availability. The service should not have a server-wide `RAPIDAPI_KEY`.

MIT license for the integration code. Data access remains subject to the API subscription and applicable source terms.

## Directory listing

[View the Glama listing](https://glama.ai/mcp/servers/Tianning-lab/property-comps-mcp-server) to browse indexed tools and directory assessments. Directory snapshots can lag releases; use this README for current authentication, supported markets and setup instructions. Live data tools require your own RapidAPI subscription and key.
