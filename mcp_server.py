"""Recorded property sales through RapidAPI or dedicated paid Router access."""
import argparse
import hmac
import os
from pathlib import Path
from typing import Annotated, Any, Literal

import httpx
from mcp.server.fastmcp import Context, FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from pydantic import Field
from starlette.requests import Request
from starlette.responses import JSONResponse

HOST = "property-comparable-sales.p.rapidapi.com"
Market = Literal["uk", "fr", "sg", "nyc", "dxb", "chi", "mia", "phl", "ct", "ie", "tw", "dc", "sea", "phx", "den", "pit"]
MARKETS = {
    "uk": ("England and Wales", "postcode", "GBP", "SW1A1AA"),
    "fr": ("France DVF; excludes 57, 67, 68 and 976", "code_postal", "EUR", "75001"),
    "sg": ("Singapore HDB resale", "postal_code", "SGD", "310195"),
    "nyc": ("New York City", "zip_code", "USD", "10001"),
    "dxb": ("Dubai emirate", "area_name", "AED", "Dubai Marina"),
    "chi": ("Cook County", "zip_code", "USD", "60606"),
    "mia": ("Miami-Dade County", "zip_code", "USD", "33101"),
    "phl": ("Philadelphia", "zip_code", "USD", "19103"),
    "ct": ("Connecticut", "town", "USD", "Greenwich"),
    "ie": ("Republic of Ireland residential", "county", "EUR", "Dublin"),
    "tw": ("Taiwan", "city", "TWD", "Taipei"),
    "dc": ("Washington DC", "zip_code", "USD", "20001"),
    "sea": ("King County", "zip_code", "USD", "98115"),
    "phx": ("Maricopa County", "zip_code", "USD", "85004"),
    "den": ("Denver County", "zip_code", "USD", "80202"),
    "pit": ("Allegheny County", "zip_code", "USD", "15222"),
}
READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=True)
mcp = FastMCP(
    "Property Comparable Sales", website_url="https://api.nwc-advisory.com",
    instructions=("Retrieve historical recorded-sale evidence, not live listings or certified valuations. "
                  "Confirm market and location; check coverage before searching. Preserve currency, units, "
                  "source, dates, missing values, filters and truncation. Returned-row statistics are not "
                  "market-wide statistics. Data calls use the caller's RapidAPI allowance or paid Router access. "
                  "Router comparable-sales calls allow at most 25 records. "
                  "Do not retry authentication, subscription or quota failures automatically."),
    host="127.0.0.1", port=int(os.getenv("MCP_PORT", "8197")),
    stateless_http=True, json_response=True,
    transport_security=TransportSecuritySettings(
        allowed_hosts=["127.0.0.1:*", "localhost:*", "api.nwc-advisory.com"],
        allowed_origins=["https://api.nwc-advisory.com"],
    ),
)


def api_key(ctx: Context | None) -> str:
    request = ctx.request_context.request if ctx is not None else None
    # HTTP callers must supply their own key, never a server-wide subscription.
    key = request.headers.get("x-rapidapi-key", "") if request is not None else os.getenv("RAPIDAPI_KEY", "")
    if not key.strip():
        raise ToolError("Authentication required: subscribe on RapidAPI and supply your own RAPIDAPI_KEY (stdio) or x-rapidapi-key header (HTTP).")
    return key.strip()


async def request_json(path: str, params: dict[str, Any], ctx: Context | None) -> dict[str, Any]:
    # Router buyers use a separate credential. Ordinary clients retain their
    # own RapidAPI subscription; no provider credential is sent to the client.
    request = ctx.request_context.request if ctx is not None else None
    authorization = request.headers.get("authorization", "") if request is not None else ""
    router_call = bool(authorization)
    if router_call:
        credential_dir = os.getenv("CREDENTIALS_DIRECTORY", "")
        try:
            expected = (Path(credential_dir) / "glama_router_key").read_text().strip() if credential_dir else ""
        except OSError:
            expected = ""
        supplied = authorization.removeprefix("Bearer ")
        try:
            apify_expected = (Path(credential_dir) / "apify_actor_key").read_text().strip() if credential_dir else ""
        except OSError:
            apify_expected = ""
        apify_call = bool(apify_expected) and authorization.startswith("Bearer ") and hmac.compare_digest(supplied, apify_expected)
        glama_call = bool(expected) and authorization.startswith("Bearer ") and hmac.compare_digest(supplied, expected)
        if not (apify_call or glama_call):
            raise ToolError("Invalid Router credential. Connect through your paid provider or use your own RapidAPI key.")
        if apify_call and (path != "/v1/comps" or params.get("market") not in {"uk", "dxb"}):
            raise ToolError("Apify pilot access supports comparable sales in England/Wales and Dubai only.")
        if path not in {"/v1/comps", "/v1/stats", "/markets"}:
            raise ToolError("This endpoint is not enabled for Router access.")
        if path == "/v1/comps" and int(params.get("limit", 10)) > 25:
            raise ToolError("Router comparable-sales calls support at most 25 records. Reduce limit to 25 or less.")
        try:
            gateway_key = (Path(credential_dir) / "glama_gateway_key").read_text().strip()
        except OSError:
            raise ToolError("Router data access is temporarily unavailable.") from None
        if not gateway_key:
            raise ToolError("Router data access is temporarily unavailable.")
        target = "http://127.0.0.1:8080" + path
        headers = {"x-gateway-secret": gateway_key, "x-rapidapi-user": "nwca-apify-actor" if apify_call else "nwca-glama-router", "x-rapidapi-subscription": "PRO"}
    else:
        key = api_key(ctx)
        target = f"https://{HOST}{path}"
        headers = {"x-rapidapi-key": key, "x-rapidapi-host": HOST}
    try:
        async with httpx.AsyncClient(timeout=30, follow_redirects=False) as client:
            response = await client.get(target, params=params, headers=headers)
    except httpx.RequestError:
        raise ToolError("Property API request failed or timed out; no transaction evidence retrieved.") from None
    if response.status_code != 200:
        guidance = {
            400: "Check the market and location parameters.",
            401: "Check your RapidAPI key and subscription.",
            403: "Check your RapidAPI key and plan access.",
            404: "Requested route or evidence was unavailable; do not infer zero sales.",
            422: "Check supported location, filters and value ranges.",
            429: "Rate or quota limit reached. Stop; do not retry automatically.",
        }.get(response.status_code, "The upstream request did not succeed.")
        raise ToolError(f"Property API HTTP {response.status_code}. {guidance}")
    try:
        data = response.json()
    except ValueError:
        raise ToolError("Property API returned invalid JSON; no usable evidence retrieved.") from None
    if not isinstance(data, dict):
        raise ToolError("Unexpected property API response shape.")
    if data.get("error") or data.get("success") is False:
        raise ToolError("Property API reported an application error; no usable evidence retrieved.")
    if router_call and path == "/v1/comps" and isinstance(data.get("results"), list) and len(data["results"]) > 25:
        raise ToolError("Source exceeded the Router record cap; no usable bounded result delivered.")
    return data


def query(location: str, market: str, months: int) -> dict[str, Any]:
    if market not in MARKETS:
        raise ToolError("Unsupported market. Call list_markets first.")
    location = location.strip()
    if not location:
        raise ToolError("A nonempty location is required.")
    return {"market": market, MARKETS[market][1]: location, "months": months}


@mcp.tool(annotations=READ_ONLY)
async def list_markets() -> dict[str, Any]:
    """Discover 16 configured property markets, location fields and currencies. No paid API call.

    This is a configuration catalog, not a live freshness or availability assertion.
    Use get_property_coverage for current source coverage before querying sales.
    """
    return {"markets": [{"market": code, "coverage": item[0], "location_parameter": item[1],
                         "currency": item[2], "example": item[3]} for code, item in MARKETS.items()],
            "catalog_version": "2.0.0", "note": "Coverage and field availability vary. Connecticut may require months=36 or longer. Check live coverage."}


@mcp.tool(annotations=READ_ONLY)
async def get_property_coverage(market: Market, ctx: Context) -> dict[str, Any]:
    """Check configured boundaries and available freshness from the market catalog.

    Use before comparable-sales research. A refresh date does not mean all sales are recent.
    One API request against the caller's subscription; unavailable fields remain unavailable.
    """
    data = await request_json("/markets", {}, ctx)
    entry = next((item for item in data.get("markets", []) if item.get("market") == market), None)
    if entry is None:
        raise ToolError("Market absent from the live catalog; coverage could not be confirmed.")
    return {"market": market, "configured_boundary": MARKETS[market][0], "catalog_metadata": entry,
            "source_endpoint": "/markets", "note": "Catalog metadata only. Dates and counts may be unavailable or approximate; inspect sales response metadata. The dedicated /v1/coverage route is not currently exposed through RapidAPI."}


@mcp.tool(annotations=READ_ONLY)
async def search_property_comps(
    location: Annotated[str, Field(min_length=1, max_length=200)],
    market: Market, ctx: Context,
    months: Annotated[int, Field(ge=1, le=360)] = 12,
    radius: Annotated[float | None, Field(gt=0, le=10)] = None,
    property_type: str | None = None,
    limit: Annotated[int, Field(ge=1, le=50)] = 10,
) -> dict[str, Any]:
    """Find recorded comparable property sales for an explicit market and location.

    Examples: Dubai Marina (dxb), SW1A1AA (uk), 10001 (nyc).
    Historical transactions, not live listings or certified valuations. Returns source fields
    unchanged, including prices, currency, dates, missing values, filters and truncation.
    Radius is miles for UK/US and kilometres elsewhere, where the source supports it.
    This tool sets relax=false: it does not silently widen the requested evidence population.
    Statistics scoped to returned_rows do not describe all matching sales. One paid/quota call.
    """
    params = query(location, market, months)
    params.update(limit=limit, relax="false")
    if radius is not None:
        params["radius_miles" if market in {"uk", "nyc", "chi", "mia", "phl", "ct", "dc", "sea", "phx", "den", "pit"} else "radius_km"] = radius
    if property_type:
        params["property_type"] = property_type
    return await request_json("/v1/comps", params, ctx)


@mcp.tool(annotations=READ_ONLY)
async def get_area_stats(
    location: Annotated[str, Field(min_length=1, max_length=200)],
    market: Market, ctx: Context,
    months: Annotated[int, Field(ge=1, le=360)] = 12,
) -> dict[str, Any]:
    """Retrieve recorded-sale statistics for a market, location and period.

    Preserve scope, sample size, currency and missing values. This tool does not accept
    property-type or radius filters; do not imply its population matches a filtered comps query.
    Use for area summaries, not a valuation of an individual property. One API allowance call.
    """
    return await request_json("/v1/stats", query(location, market, months), ctx)


@mcp.custom_route("/health", methods=["GET"])
async def health(request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok", "version": "2.0.0", "upstream_checked": False})


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio")
    args = parser.parse_args()
    mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
