"""
Property Comps MCP Server
Enables Claude, ChatGPT, and other AI agents to look up comparable property sales
across 16 global markets via the Model Context Protocol.

Install: pip install mcp httpx
Run:     python mcp_server.py
Config:  Add to Claude Desktop's claude_desktop_config.json or Claude Code's settings

Example queries an AI agent can answer:
- "What are comparable sales near 10001 in NYC?"
- "What's the median price in Dubai Marina?"
- "Compare Seattle vs Phoenix property prices"
- "Show me recent sales near SW1A in London"
"""

import httpx
from mcp.server.fastmcp import FastMCP

# ── Market Configuration ──

MARKETS = {
    "uk": {
        "name": "United Kingdom",
        "base_url": "https://property.nwc-advisory.com",
        "location_param": "postcode",
        "location_example": "SW1A1AA",
        "radius_param": "radius_miles",
        "currency": "GBP",
        "transactions": "31M",
    },
    "fr": {
        "name": "France",
        "base_url": "https://property-fr.nwc-advisory.com",
        "location_param": "code_postal",
        "location_example": "75001",
        "radius_param": "radius_km",
        "currency": "EUR",
        "transactions": "8.3M",
    },
    "sg": {
        "name": "Singapore",
        "base_url": "https://property-sg.nwc-advisory.com",
        "location_param": "postal_code",
        "location_example": "310093",
        "radius_param": "radius_km",
        "currency": "SGD",
        "transactions": "973K",
    },
    "nyc": {
        "name": "New York City",
        "base_url": "https://property-nyc.nwc-advisory.com",
        "location_param": "zip_code",
        "location_example": "10001",
        "radius_param": "radius_miles",
        "currency": "USD",
        "transactions": "505K",
    },
    "chi": {
        "name": "Chicago",
        "base_url": "https://property-chi.nwc-advisory.com",
        "location_param": "zip_code",
        "location_example": "60606",
        "radius_param": "radius_miles",
        "currency": "USD",
        "transactions": "282K",
    },
    "dxb": {
        "name": "Dubai",
        "base_url": "https://property-dxb.nwc-advisory.com",
        "location_param": "area_name",
        "location_example": "Dubai Marina",
        "radius_param": "radius_km",
        "currency": "AED",
        "transactions": "1M",
    },
    "mia": {
        "name": "Miami",
        "base_url": "https://property-miami.nwc-advisory.com",
        "location_param": "zip_code",
        "location_example": "33101",
        "radius_param": "radius_miles",
        "currency": "USD",
        "transactions": "284K",
    },
    "phl": {
        "name": "Philadelphia",
        "base_url": "https://property-phl.nwc-advisory.com",
        "location_param": "zip_code",
        "location_example": "19103",
        "radius_param": "radius_miles",
        "currency": "USD",
        "transactions": "240K",
    },
    "ct": {
        "name": "Connecticut",
        "base_url": "https://property-ct.nwc-advisory.com",
        "location_param": "town",
        "location_example": "Greenwich",
        "radius_param": "radius_miles",
        "currency": "USD",
        "transactions": "282K",
    },
    "ie": {
        "name": "Ireland",
        "base_url": "https://property-ie.nwc-advisory.com",
        "location_param": "county",
        "location_example": "Dublin",
        "radius_param": "radius_km",
        "currency": "EUR",
        "transactions": "230K",
    },
    "tw": {
        "name": "Taiwan",
        "base_url": "https://property-tw.nwc-advisory.com",
        "location_param": "city_en",
        "location_example": "Taipei",
        "radius_param": "radius_km",
        "currency": "TWD",
        "transactions": "669K",
    },
    "dc": {
        "name": "Washington DC",
        "base_url": "https://property-dc.nwc-advisory.com",
        "location_param": "zip_code",
        "location_example": "20001",
        "radius_param": "radius_miles",
        "currency": "USD",
        "transactions": "256K",
    },
    "sea": {
        "name": "Seattle",
        "base_url": "https://property-us.nwc-advisory.com",
        "location_param": "zip_code",
        "location_example": "98115",
        "radius_param": "radius_miles",
        "currency": "USD",
        "transactions": "803K",
        "api_prefix": "/api/sea",
    },
    "phx": {
        "name": "Phoenix",
        "base_url": "https://property-us.nwc-advisory.com",
        "location_param": "zip_code",
        "location_example": "85004",
        "radius_param": "radius_miles",
        "currency": "USD",
        "transactions": "841K",
        "api_prefix": "/api/phx",
    },
    "den": {
        "name": "Denver",
        "base_url": "https://property-us.nwc-advisory.com",
        "location_param": "zip_code",
        "location_example": "80202",
        "radius_param": "radius_miles",
        "currency": "USD",
        "transactions": "53K",
        "api_prefix": "/api/den",
    },
    "pit": {
        "name": "Pittsburgh",
        "base_url": "https://property-us.nwc-advisory.com",
        "location_param": "zip_code",
        "location_example": "15222",
        "radius_param": "radius_miles",
        "currency": "USD",
        "transactions": "288K",
        "api_prefix": "/api/pit",
    },
}


def detect_market(location: str) -> str:
    """Auto-detect market from location format."""
    loc = location.strip()

    # UK postcode pattern (letters+digits+space+digit+letters)
    if len(loc) >= 5 and loc[0].isalpha() and any(c.isdigit() for c in loc[:4]):
        if " " in loc or len(loc) <= 8:
            return "uk"

    # Singapore (6 digits)
    if len(loc) == 6 and loc.isdigit():
        return "sg"

    # 5-digit codes: distinguish US ZIP from French postal code
    if len(loc) == 5 and loc.isdigit():
        first2 = int(loc[:2])
        first3 = loc[:3]

        us_nyc = ("100", "101", "102", "103", "104", "110", "111", "112", "113", "114", "116")
        us_mia = ("330", "331", "332", "333", "334", "341")
        us_phl = ("190", "191", "192", "193", "194")
        us_chi = ("604", "605", "606", "607", "608")
        us_ct = ("060", "061", "062", "063", "064", "065", "066", "067", "068", "069")
        us_dc = ("200", "201", "202", "203", "204", "205")
        us_sea = ("980", "981", "982", "983", "984")
        us_phx = ("850", "851", "852", "853", "855")
        us_den = ("800", "801", "802", "803", "804")
        us_pit = ("150", "151", "152", "153", "154", "155", "156")

        if first3 in us_nyc:
            return "nyc"
        if first3 in us_mia:
            return "mia"
        if first3 in us_phl:
            return "phl"
        if first3 in us_chi:
            return "chi"
        if first3 in us_ct:
            return "ct"
        if first3 in us_dc:
            return "dc"
        if first3 in us_sea:
            return "sea"
        if first3 in us_phx:
            return "phx"
        if first3 in us_den:
            return "den"
        if first3 in us_pit:
            return "pit"

        if first2 == 0 or first2 > 95:
            return "nyc"  # default US

        return "fr"

    # Named locations
    loc_lower = loc.lower()
    if any(w in loc_lower for w in ["dubai", "marina", "jumeirah", "palm", "jbr", "downtown"]):
        return "dxb"
    if any(w in loc_lower for w in ["greenwich", "stamford", "hartford", "new haven", "connecticut"]):
        return "ct"
    if any(w in loc_lower for w in ["dublin", "cork", "galway", "limerick"]):
        return "ie"
    if any(w in loc_lower for w in ["taipei", "kaohsiung", "taichung", "tainan"]):
        return "tw"
    if any(w in loc_lower for w in ["bukit", "ang mo", "tampines", "woodlands", "jurong", "toa payoh"]):
        return "sg"
    if any(w in loc_lower for w in ["washington dc", "capitol hill dc", "georgetown dc"]):
        return "dc"
    if any(w in loc_lower for w in ["seattle", "bellevue wa", "redmond wa", "tacoma"]):
        return "sea"
    if any(w in loc_lower for w in ["phoenix", "scottsdale", "tempe az", "mesa az", "chandler az"]):
        return "phx"
    if any(w in loc_lower for w in ["denver", "aurora co", "lakewood co", "boulder co"]):
        return "den"
    if any(w in loc_lower for w in ["pittsburgh", "mt lebanon", "squirrel hill"]):
        return "pit"

    return "uk"  # fallback


# ── MCP Server ──

mcp = FastMCP(
    "Property Comps",
    instructions=(
        "You have access to property comparable sales data across 16 global markets. "
        "Use search_property_comps to find recent sales near a location, "
        "get_area_stats for market statistics, and list_markets to see all available markets. "
        "Markets auto-detect from location format (postcodes, ZIP codes, area names)."
    ),
)


@mcp.tool()
async def search_property_comps(
    location: str,
    market: str = "",
    months: int = 12,
    radius: float = 1.0,
    property_type: str = "",
    limit: int = 10,
) -> str:
    """Search for comparable property sales near a location.

    Covers 16 markets: UK, France, Singapore, NYC, Chicago, Dubai, Miami,
    Philadelphia, Connecticut, Ireland, Taiwan, Washington DC, Seattle, Phoenix, Denver, Pittsburgh.
    Returns recent sales with price, date, address, property type, and area statistics.

    Args:
        location: Postcode, ZIP code, or area name. Examples: SW1A1AA (UK), 10001 (NYC), 75001 (Paris), Dubai Marina, 310093 (Singapore)
        market: Market code (optional, auto-detected from location). One of: uk, fr, sg, nyc, chi, dxb, mia, phl, ct, ie, tw, dc, sea, phx, den, pit
        months: Look-back period in months (default: 12)
        radius: Search radius in miles (UK/US) or km (others). Default: 1.0
        property_type: Filter by type. UK: D/S/T/F. NYC: Condo/1-Family. SG: 3 ROOM/4 ROOM/5 ROOM. Optional.
        limit: Max results (default: 10)
    """
    market_key = market or detect_market(location)
    mkt = MARKETS.get(market_key)
    if not mkt:
        return f"Unknown market: {market_key}. Use list_markets to see options."

    params = {
        mkt["location_param"]: location,
        mkt["radius_param"]: radius,
        "months": months,
        "limit": limit,
    }
    if property_type:
        params["property_type"] = property_type

    prefix = mkt.get("api_prefix", "")
    url = f"{mkt['base_url']}{prefix}/v1/comps"

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
    except httpx.HTTPStatusError as e:
        return f"API error ({e.response.status_code}): {e.response.text[:500]}"
    except Exception as e:
        return f"Connection error to {mkt['name']}: {e}"

    results = data.get("results", [])
    stats = data.get("statistics", {})
    count = data.get("count", len(results))

    lines = [f"**{mkt['name']}** - {count} comparable sales found near {location}\n"]

    if stats:
        lines.append(
            f"**Statistics:** Median: {mkt['currency']} {stats.get('median', 'N/A'):,} | "
            f"Average: {mkt['currency']} {stats.get('average', 'N/A'):,} | "
            f"Range: {mkt['currency']} {stats.get('min', 'N/A'):,} - {mkt['currency']} {stats.get('max', 'N/A'):,}\n"
        )

    for i, r in enumerate(results[:limit], 1):
        price = r.get("price") or r.get("sale_price") or r.get("resale_price", 0)
        date = r.get("date") or r.get("sale_date", "")
        address = r.get("address") or r.get("street_name", "")
        ptype = r.get("property_type") or r.get("flat_type", "")
        dist = r.get("distance_miles") or r.get("distance_km", "")
        area = r.get("floor_area_sqm") or r.get("gross_sqft", "")

        lines.append(f"{i}. {mkt['currency']} {price:,} | {date} | {ptype} | {address}")
        if dist:
            lines.append(f"   Distance: {dist} | Area: {area}")

    lines.append(f"\nData source: {mkt['name']} government property registry")
    return "\n".join(lines)


@mcp.tool()
async def get_area_stats(
    location: str,
    market: str = "",
    months: int = 12,
) -> str:
    """Get price statistics for a property market area.

    Returns median, average, min, max prices with breakdown by property type.
    Covers all 16 markets.

    Args:
        location: Postcode, ZIP code, or area name
        market: Market code (optional, auto-detected)
        months: Look-back period in months (default: 12)
    """
    market_key = market or detect_market(location)
    mkt = MARKETS.get(market_key)
    if not mkt:
        return f"Unknown market: {market_key}. Use list_markets to see options."

    params = {
        mkt["location_param"]: location,
        "months": months,
    }

    prefix = mkt.get("api_prefix", "")
    url = f"{mkt['base_url']}{prefix}/v1/stats"

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
    except httpx.HTTPStatusError as e:
        return f"API error ({e.response.status_code}): {e.response.text[:500]}"
    except Exception as e:
        return f"Connection error to {mkt['name']}: {e}"

    stats = data.get("stats", data.get("statistics", {}))
    by_type = data.get("by_type", {})

    lines = [f"**{mkt['name']}** - Area statistics for {location}\n"]

    if stats:
        lines.append(f"Median: {mkt['currency']} {stats.get('median', 'N/A'):,}")
        lines.append(f"Average: {mkt['currency']} {stats.get('average', 'N/A'):,}")
        lines.append(f"Min: {mkt['currency']} {stats.get('min', 'N/A'):,}")
        lines.append(f"Max: {mkt['currency']} {stats.get('max', 'N/A'):,}")
        lines.append(f"Transactions: {stats.get('count', 'N/A')}")

    if by_type:
        lines.append("\n**By property type:**")
        for ptype, pstats in by_type.items():
            lines.append(
                f"- {ptype}: Median {mkt['currency']} {pstats.get('median', 'N/A'):,} ({pstats.get('count', 0)} sales)"
            )

    return "\n".join(lines)


@mcp.tool()
async def list_markets() -> str:
    """List all 11 available property markets with transaction counts and location examples."""
    lines = ["Available property markets:\n"]
    for key, m in MARKETS.items():
        lines.append(
            f"- **{m['name']}** ({key}): {m['transactions']} transactions, "
            f"currency {m['currency']}, example: {m['location_param']}={m['location_example']}"
        )
    lines.append("\nTotal: 43M+ transactions across 16 markets.")
    lines.append("Data from official government registries.")
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run(transport="stdio")
