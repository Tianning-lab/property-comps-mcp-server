# Property Comps MCP Server

An MCP (Model Context Protocol) server that gives AI agents access to comparable property sales data across 11 global markets. 4.2M+ government-recorded transactions.

Works with Claude Desktop, Claude Code, and any MCP-compatible AI client.

## What It Does

Ask your AI assistant questions like:
- "What are comparable sales near 10001 in NYC?"
- "What's the median property price in Dubai Marina?"
- "Show me recent sales near SW1A1DA in London"
- "Compare property prices in Singapore postal code 310093"

The server queries official government property registries and returns real transaction data — not estimates.

## Markets

| Market | Transactions | Source | Currency |
|--------|-------------|--------|----------|
| United Kingdom | 31,000,000 | HM Land Registry | GBP |
| France | 8,300,000 | DVF (data.gouv.fr) | EUR |
| Dubai | 1,006,000 | Dubai Land Department | AED |
| Singapore | 973,000 | Housing & Development Board | SGD |
| Taiwan | 669,000 | Ministry of Interior | TWD |
| New York City | 505,000 | NYC Dept of Finance | USD |
| Miami | 284,000 | Miami-Dade County | USD |
| Connecticut | 282,000 | Office of Policy & Management | USD |
| Philadelphia | 240,000 | Office of Property Assessment | USD |
| Ireland | 230,000 | Property Price Register | EUR |
| Chicago | 200,000+ | Cook County Assessor | USD |

## Tools

| Tool | Description |
|------|-------------|
| `search_property_comps` | Search comparable sales by location and radius. Returns prices, dates, addresses, property types, and statistics. |
| `get_area_stats` | Get area price statistics: median, average, min, max, broken down by property type. |
| `list_markets` | List all 11 available markets with transaction counts and examples. |

## Installation

```bash
pip install mcp httpx
```

## Setup — Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "property-comps": {
      "command": "python",
      "args": ["path/to/mcp_server.py"]
    }
  }
}
```

On macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
On Windows: `%APPDATA%\Claude\claude_desktop_config.json`

## Setup — Claude Code

```bash
claude mcp add property-comps python /path/to/mcp_server.py
```

## How It Works

The server auto-detects the market from your location format:

| Input | Detected Market |
|-------|----------------|
| `SW1A1DA` | UK (postcode pattern) |
| `10001` | NYC (ZIP code range) |
| `75001` | France (postal code range) |
| `310093` | Singapore (6-digit code) |
| `Dubai Marina` | Dubai (area name) |
| `Greenwich` | Connecticut (town name) |
| `Dublin` | Ireland (county name) |
| `Taipei` | Taiwan (city name) |

You can also specify the market explicitly: `market="uk"`, `market="nyc"`, etc.

## Example

**User:** "What are recent property sales near 10001 in NYC?"

**AI Response:**
```
New York City - 42 comparable sales found near 10001

Statistics: Median: USD 515,000 | Average: USD 892,000 | Range: USD 185,000 - USD 3,200,000

1. USD 515,000 | 2025-12-23 | Condo | 123 W 23rd St, Manhattan
2. USD 1,250,000 | 2025-11-15 | Condo | 45 W 25th St, Manhattan
3. USD 375,000 | 2025-10-30 | 1-Family | 310 E 23rd St, Manhattan

Data source: New York City government property registry
```

## Data

All data comes from official government property registries. Updated monthly. Every result is an actual recorded sale — not an estimate, not a listing price.

## API

This MCP server connects to the Property Comps API at `api.nwc-advisory.com`. The API is also available directly via:
- [RapidAPI](https://rapidapi.com) — search "Property Comparable Sales"
- [Swagger docs](https://api.nwc-advisory.com/docs)

## License

MIT
