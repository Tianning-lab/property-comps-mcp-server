# UK house prices API: build an England-and-Wales comparable-sales agent

Answer a concrete question: **What recorded property sales near this postcode can support further research?** This tutorial retrieves up to three nearby sales, preserves the source evidence, and explains the result without treating it as a certified valuation.

NWCA's `market=uk` dataset covers **England and Wales**, not Scotland or Northern Ireland. The API supplies historical sold prices, not asking prices, rentals or live listings. A successful request costs **0.01 USDC on Base mainnet**, for up to 25 records. This tutorial makes one request, not one request per record.

## 1. Evaluate a real sample for free

Download the [sample evidence excerpt](https://api.nwc-advisory.com/tutorials/uk-sold-prices-sample.json). It was captured during verification on 2026-12-25; it is a static excerpt, not a current query or a full response. Source values are preserved, and address fields are omitted from this demonstration excerpt. The sample reports source data through 2026-10-30; query responses may report a different date.

Example input: postcode `SW1A1AA`, lookback 24 months, limit 3. Returned sales can be nearby postcodes rather than exact-postcode matches. The response includes the effective radius and distances. Three returned records do not describe the entire area's distribution.

## 2. Inspect the endpoint without a wallet

```sh
curl -i 'https://api.nwc-advisory.com/agent-payments/comps?market=uk&postcode=SW1A1AA&months=24&limit=3'
```

Expected: `402 Payment Required`. This is a price quote, not a failed payment. Reading it is free. It describes native USDC on Base (`eip155:8453`), a price of `10000` token units (0.01 USDC), and NWCA's receiving address.

## 3. Install the example client

Python 3.10 or later:

```sh
python -m pip install cdp-sdk 'x402[evm,httpx]'
curl -o uk_agent.py https://api.nwc-advisory.com/tutorials/uk_agent.py
python uk_agent.py --postcode SW1A1AA --limit 3
```

On Windows PowerShell, use `curl.exe` for the download. Inspect the downloaded source before running it. The final command checks the actual payment challenge and exits without accessing a wallet or spending money.

## 4. Authorize one paid request

Use your own Coinbase Developer Platform credentials and an existing CDP buyer account funded with native USDC on Base. Configure these environment variables using your local secret manager or environment; never paste their values into an agent conversation or commit them:

- `CDP_API_KEY_ID`
- `CDP_API_KEY_SECRET`
- `CDP_WALLET_SECRET`
- `CDP_BUYER_ACCOUNT_NAME` — the name of your existing funded CDP account

The example uses your CDP account for signing. It does not require NWCA credentials or a RapidAPI subscription. Follow the [official Coinbase buyer setup](https://docs.cdp.coinbase.com/x402/buyer/quickstart) if you do not have a buyer account yet; its testnet examples must be adapted to Base mainnet for this public endpoint.

When you intend to spend 0.01 USDC, run:

```sh
python uk_agent.py --postcode SW1A1AA --months 24 --limit 3 --pay --output uk-evidence
```

The client verifies the exact endpoint, chain, token, recipient and 0.01 USDC amount. It disables redirects and sets a 0.01 USDC SDK spending cap. It writes an attempt marker before the paid call and does not reuse an existing output directory. A successful response saves `evidence.json` with the full source response and `receipt.json` with the settlement receipt.

A fresh output directory represents another purchase, not a free retry. After any connection failure, inspect the existing receipt and wallet activity before trying again.

## 5. Give an agent an evidence-based task

After a user authorizes the purchase, provide the saved evidence to the agent with a task such as:

> Summarize these recorded sales near the requested postcode. State the sale dates, prices in GBP, distances, property types and source coverage date. Preserve missing values. Distinguish the returned sample from area-wide statistics. Explain why this evidence alone is not a valuation of a specific property.

The Python client prints a compact version with these fields. For autonomous integration, make the purchase an explicitly budgeted tool call; the language model should not receive wallet secrets. A request for area-wide statistics requires a separate `/stats` call and another 0.01 USDC authorization.

## Errors and scope

| Result | Meaning | Next action |
| --- | --- | --- |
| Unpaid 402 | Payment challenge | Inspect terms; fund/authorize only if intended |
| 400 | Invalid or unsupported inputs | Correct inputs before paying |
| 404 | No matching evidence | Review postcode, lookback and coverage; do not infer that no property exists |
| 502/503 | Source/service unavailable | No successful data result; inspect any receipt before retrying |
| Paid 200 with successful receipt | Evidence delivered and payment settled | Save raw evidence and provenance |

CSV downloads cost 0.01 USDC and are limited to 25 sales. PDF property reports cost **5 USDC** and are a separate purchase; this example never calls the PDF route.

[All endpoints and markets](https://api.nwc-advisory.com/x402-endpoints.md) · [Free market-specific schemas](https://api.nwc-advisory.com/agent-payments/markets) · [Python source](https://api.nwc-advisory.com/tutorials/uk_agent.py)

## Connect to an actual agent

Use the [MCP starter walkthrough](https://api.nwc-advisory.com/tutorials/agent-integration.html) and [downloadable ZIP](https://api.nwc-advisory.com/tutorials/uk-agent-starter.zip) to test a real agent-tool connection with the free sample, then load purchased evidence. The walkthrough also covers live searches through the existing RapidAPI MCP server.
