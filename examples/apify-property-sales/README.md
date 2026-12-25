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

Target launch pricing is **USD 0.01 for one successful live query**, returning up to 25 sale records. The event is per query, not per returned record. A valid response with zero matches counts as a successful query. Input errors, upstream failures and malformed responses trigger no data event. Sample mode triggers no data event. Check the live Apify pricing panel for applicable platform charges before running.

The publisher must configure pay-per-event billing before enabling live mode. This source package is not yet a published Actor or an active Apify offer. No additional RapidAPI subscription or cryptocurrency wallet is intended for Apify buyers. PDF reports are not included in this Actor.

## Evidence limits

Recorded historical sales are not live listing inventory, certified appraisals or a guarantee of present market value. Nearby sales may not be equivalent comparables. Respect each source's dates, currency, geographic scope, missing fields and data-use terms. Sale prices alone do not establish rental yield. This pilot supports two markets even though NWCA's wider catalogue includes others.

## Developer resources

- [API documentation](https://api.nwc-advisory.com/docs)
- [Coverage catalogue](https://api.nwc-advisory.com/agent-payments/markets)
- [Postman starter](https://www.postman.com/martian-water-7091520/nwca-property-data-api/overview)
- [Integration tutorial](https://api.nwc-advisory.com/tutorials/agent-integration.html)
- [NWCA](https://nwc-advisory.com)

For integration support, use the Actor's Issues tab after publication. Do not post credentials or customer data.
