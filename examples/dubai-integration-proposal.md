# Combine recorded Dubai sales with a separate rules tool

This is an integration design for developers of property assistants. It is not an announced partnership or a tested integration with a third-party rules server.

## The workflow

1. Confirm that the user means Dubai Marina in Dubai, and whether they want historical sale evidence or listings. NWCA supplies historical transactions, not current inventory.
2. Connect the NWCA MCP server using your own RapidAPI subscription. Call `list_markets`, then `get_property_coverage` for `dxb`.
3. Retrieve evidence with `search_property_comps`:

```json
{"market":"dxb","location":"Dubai Marina","months":24,"limit":3}
```

4. Preserve `actual_worth`, `sale_date`, `_meta.currency`, `area_resolution`, `total_matching`, `truncated` and `statistics.scope` when present. Keep unknowns unknown. A small returned sample is not the area's complete price distribution.
5. If the user wants a purchase-cost illustration, obtain an explicit hypothetical purchase price from them. Do not silently convert a nearby sale into a valuation of their property.
6. Pass that assumption to a separately selected rules/costs tool. Inspect its current input schema and source dates first. Keep its source attribution separate from NWCA transaction evidence.
7. Present historical evidence, user assumptions and calculated costs as separate sections. State the coverage dates, missing inputs and limits of each source. Stop if either tool returns an error rather than inventing the missing result.

## Why separate the sources?

A rules dataset can explain applicable fees without containing transaction evidence. A comparable-sales API can return recorded prices without determining all fees or personal eligibility. An agent should preserve these boundaries when combining tools.

One public example of a separate rules server is [Taza's dubai-rules-mcp](https://github.com/taza-ae/dubai-rules-mcp). Its README, reviewed 25 December 2026, says that this server does not contain deal prices, rents, yields or building data. This is a potential complementary integration, not an endorsement, affiliation or claim about all Taza products. Review its documentation, license and current behavior before using it.

## Acceptance checks

- Unsupported locations produce an explicit limitation.
- Recorded transactions retain their original values, currency, dates and metadata.
- The purchase price used by the costs tool is clearly labelled as a user assumption.
- Results retain each provider's provenance and scope.
- Failed tools never produce a successful-looking combined answer.
- No rental yield is calculated without appropriate rent and expense evidence.

NWCA hosted MCP: `https://api.nwc-advisory.com/mcp`, using the caller's `x-rapidapi-key`. Requests consume the caller's plan. Separate x402 endpoints charge 0.01 USDC for successful data requests and 5 USDC for PDF reports; they are not the authentication mechanism for this hosted MCP connection.

[Connection instructions](../README.md) · [Free UK sample demo](https://api.nwc-advisory.com/tutorials/property-agent-demo.html) · [Report an integration blocker](https://github.com/Tianning-lab/property-comps-mcp-server/issues/new?template=integration-feedback.yml)
