# Connect NWCA property evidence to an agent

Start with the free downloadable [UK agent starter ZIP](https://api.nwc-advisory.com/tutorials/uk-agent-starter.zip). It includes a real static sample, a local MCP evidence tool, a payment client, and a protocol smoke test. No wallet or model API key is needed to test the MCP connection. Historical sales in England and Wales only; not live listings or certified appraisals.

## Choose your integration

| Need | Route | Billing |
| --- | --- | --- |
| Evaluate agent answers with no account | Local sample MCP tool below | Free, static evidence |
| Use a purchased response repeatedly in an agent | x402 client, then local evidence MCP tool | 0.01 USDC per successful data request; local reads free |
| Let an agent search different locations directly | Existing hosted MCP with your RapidAPI subscription | Your RapidAPI plan and allowance; no Coinbase wallet |

The local evidence tool never pays and never retrieves new records. The hosted MCP is a separate live integration using RapidAPI authentication. The payment routes are not a wallet-enabled remote MCP server.

## 1. Run a free integration test

Download and extract the ZIP. In its folder, create a Python 3.10+ virtual environment and install the tested MCP version:

```sh
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\python.exe -m pip install -r requirements-mcp.txt
.venv\Scripts\python.exe test_evidence_mcp.py
# macOS / Linux:
.venv/bin/python -m pip install -r requirements-mcp.txt
.venv/bin/python test_evidence_mcp.py
```

Run only your operating system's commands. A successful test prints `PASS`. It starts an actual stdio MCP session, discovers both tools, reads the sample, preserves the response exactly, and checks that a different postcode produces an error. This verifies the connection; it does not run a language model or purchase data.

## 2. Connect an MCP-capable desktop agent

Configure a local stdio MCP server in your agent client. Set the command to the **absolute path of the virtual environment's Python** and pass the absolute script and evidence paths as arguments. In clients using `mcpServers` JSON, adapt this template:

```json
{
  "mcpServers": {
    "nwca-uk-evidence": {
      "command": "C:/YOUR/PATH/uk-agent-starter/.venv/Scripts/python.exe",
      "args": [
        "C:/YOUR/PATH/uk-agent-starter/uk_evidence_mcp.py",
        "--evidence",
        "C:/YOUR/PATH/uk-agent-starter/uk-sold-prices-sample.json"
      ]
    }
  }
}
```

On macOS/Linux the Python path ends in `.venv/bin/python`. Configuration locations and enclosing JSON differ between clients. Restart or reconnect the server after changing the configuration. No environment credentials are needed for this local tool.

Try this task:

> Use evidence_scope, then recorded_sales for SW1A 1AA. Show a table of sale date, price in GBP, postcode, property type and distance. State the source coverage date and that this is a static sample. Explain which evidence is missing before assessing a specific property. Do not estimate rent, yield or a current valuation from these rows.

Expected: three sample sales, the original query radius, a source date of 2026-10-30, and an explicit sample limitation. These are acceptance checks for this bundled sample, not expected values for future purchases. Unknown fields must remain unknown. The source file fingerprint lets you identify exactly which snapshot an answer used; it is not a signature or proof of source authenticity.

## 3. Replace the sample with a purchased response

Follow the [UK payment tutorial](https://api.nwc-advisory.com/tutorials/uk-house-prices-api.html) to inspect the price, configure your own CDP account privately, and authorize one request:

```sh
python uk_agent.py --postcode SW1A1AA --months 24 --limit 3 --pay --output uk-evidence
```

Use the virtual environment's Python and install the payment tutorial dependencies first. This spends **0.01 USDC on Base** for a successful data request. The CLI writes `evidence.json` and `receipt.json`. Do not give the wallet environment to the agent process.

Change only the MCP configuration's evidence argument to the absolute path of `uk-evidence/evidence.json`, then reconnect. The same tools now read that purchased snapshot. Reading it repeatedly incurs no further API charges. To query a different postcode or refresh the data, the owner must authorize another CLI purchase and load the new file. An existing output directory blocks repeat attempts; inspect prior receipts before retrying after a network failure.

## 4. Enable live searches through the existing hosted MCP

For an agent that must choose locations during a conversation, subscribe on [RapidAPI](https://rapidapi.com/NWCA/api/property-comparable-sales/pricing) and configure a Streamable HTTP MCP connection:

```json
{
  "url": "https://api.nwc-advisory.com/mcp",
  "headers": {"x-rapidapi-key": "YOUR_OWN_RAPIDAPI_KEY"}
}
```

This is a connection fragment, not a universal client configuration. Use your client's private secret storage. Custom header support is required; this is not OAuth. For local stdio setup, use the [published MCP server instructions](https://github.com/Tianning-lab/property-comps-mcp-server). Data tools use your RapidAPI quota and any applicable plan charges.

Agent workflow:

1. Call `list_markets` and confirm `uk` means England and Wales.
2. Call `get_property_coverage` for `uk`; catalog metadata is not a guarantee of complete coverage.
3. Confirm the user's postcode, then call `search_property_comps` with `{"market":"uk","location":"SW1A1AA","months":24,"limit":3}`.
4. Cite the returned evidence and metadata. Stop on errors or insufficient evidence. Do not silently substitute sample data.

## A small integration pilot

Begin with one workflow: an assistant that supplies recorded comparable-sale evidence near a confirmed postcode. Evaluate five relevant postcodes, including a sparse-data case. Keep a simple local record of query, successful delivery, latency, evidence usefulness, source freshness and whether the user returned for another session. Exclude your own tests from customer counts.

Success means the agent uses the correct postcode, preserves price/currency/date/nulls, describes coverage limits, and an independent buyer returns because the evidence is useful. A tool being installed or a seller-funded payment is not customer validation.

Other markets use their own schemas and source fields; this local loader deliberately accepts only UK/GBP evidence. Standard data requests are 0.01 USDC. PDF reports cost **5 USDC** and are not called by this starter.

[All endpoints](https://api.nwc-advisory.com/x402-endpoints.md) | [MCP server source](https://github.com/Tianning-lab/property-comps-mcp-server) | [MCP client/server concepts](https://modelcontextprotocol.io/docs/develop/build-server)
