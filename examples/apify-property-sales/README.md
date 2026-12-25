# NWCA Recorded Property Sales

Find recorded property-sale evidence by **England/Wales postcode** or **Dubai area**. Build sold-price views, property research dashboards and AI-agent workflows without maintaining registry imports.

This Actor queries NWCA's existing property service. It does not scrape property portals. Returned records preserve original fields, prices, currencies, dates and source metadata. England/Wales coverage excludes Scotland and Northern Ireland. Dubai searches use area names, such as Dubai Marina.

## Try the sample

```json
{"mode":"sample"}
```

Sample mode returns a fixed England/Wales excerpt captured on 25 December 2026. It makes no property query and triggers no `successful-query` event. Search fields are ignored in sample mode. The sample's source-data cutoff is 30 October 2026; it is not a current freshness claim. Address fields were omitted from this fixture.

## Query England and Wales

```json
{"mode":"live","market":"uk","location":"SW1A1AA","months":24,"limit":10}
```

## Query Dubai

```json
{"mode":"live","market":"dxb","location":"Dubai Marina","months":24,"limit":10}
```

Use a complete postcode for England/Wales. The Actor supports 1–360 lookback months and at most 25 returned records. Available source history can be shorter than the requested period. The query does not automatically broaden filters.

## What you receive

Each run writes **one dataset item containing the entire query response**:

- `mode`: sample or live; live means a fresh query of historical records.
- `market`, `query`: the market and actual request parameters.
- `returned_count`: number of rows returned, not market-wide sales volume.
- `notice`: evidence limits and sample notice where applicable.
- `data`: the original response, including `results` and `_meta`.

The output schema exposes a JSON evidence link for humans and AI agents. Preserve market-specific field names and missing values. For example, UK and Dubai price/date fields need not have identical names. Do not infer floor area, rent, bedrooms or other missing attributes.

## Pricing

Pricing is **USD 0.01 for one successful live query**, returning up to 25 sale records. The event is per query, not per returned record. A valid response with zero matches counts as a successful query. Input errors, upstream failures and malformed responses trigger no data event. Sample mode triggers no data event. Platform usage is included in the configured event price; check the Apify pricing panel before running.

No additional RapidAPI subscription or cryptocurrency wallet is needed for Apify buyers. PDF reports are not included in this Actor.

## Connect an AI agent

Use the Actor identifier `nwca/nwca-recorded-property-sales` with Apify's MCP integration. Open the Actor's **Connect** menu for client setup, or use [Apify MCP setup](https://mcp.apify.com/?tools=actors%2Cdocs%2Cnwca%2Fnwca-recorded-property-sales). Authenticate with your own Apify account and authorize a spending limit.

Example task: "Find up to 10 recorded property sales in Dubai Marina during the last 24 months. Preserve the source dates, currency and coverage notes."

Start with sample mode to inspect the schema. Switch explicitly to live mode for a location query. The agent must read `data._meta` and distinguish no matches from failed queries. Tool availability does not mean that every Claude or ChatGPT session will automatically discover or call this Actor.

If the Console table preview fails, use **Export → JSON** or the dataset items API. The dataset contains one response envelope with sale records inside `data.results`.

## Evidence limits

Recorded historical sales are not live listing inventory, certified appraisals or a guarantee of present market value. Nearby sales may not be equivalent comparables. Respect each source's dates, currency, geographic scope, missing fields and data-use terms. Sale prices alone do not establish rental yield. This pilot supports two markets even though NWCA's wider catalogue includes others.

## Developer resources

- [API documentation](https://api.nwc-advisory.com/docs)
- [Coverage catalogue](https://api.nwc-advisory.com/agent-payments/markets)
- [Postman starter](https://www.postman.com/martian-water-7091520/nwca-property-data-api/overview)
- [Integration tutorial](https://api.nwc-advisory.com/tutorials/agent-integration.html)
- [NWCA](https://nwc-advisory.com)

For integration support, use the Actor's Issues tab after publication. Do not post credentials or customer data.
