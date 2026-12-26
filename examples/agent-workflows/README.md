# Two runnable research workflows

Python 3.10+. Download and extract this starter. Run commands from its folder. Samples are bundled: no signup, network request, wallet or model API key is needed. The runner prepares evidence; your chosen AI client interprets it.

## 1. England-and-Wales comparable sales

```sh
python workflow.py property
```

The command prints a new JSON path under `evidence/`. Expected: mode `sample`, three historical sale records near the original query SW1A 1AA, currency GBP, 0.5-mile query radius and source coverage 2026-10-30. The sample was captured 2026-12-25 and omits addresses. Returned postcodes differ because this is a radius search.

Give your agent that file and this task:

> Show the recorded sales in a table with original GBP prices, sale dates, postcodes, property types and distances. State the query radius, coverage date and sample status. Explain what evidence is missing before assessing a specific property. Do not infer a valuation, rent or yield.

## 2. US economic research

```sh
python workflow.py economic
```

Expected: a fixed 2026-12-25 inflation example with two analyses. This free sample is NOT a hiring dataset. It retains incomplete-history warnings; a requested 12-month window is not necessarily 12 available observations.

Agent task:

> Compare the two included inflation measures with their returned medians. State each observation date, units, available observations, seasonal adjustment and warnings. Do not infer a trend when the response says insufficient data. Do not forecast.

## 3. Connect the evidence to your agent through MCP

Create a virtual environment and install `requirements-mcp.txt`. Use the Python command appropriate to your OS:

```sh
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\python.exe -m pip install -r requirements-mcp.txt
# macOS/Linux:
.venv/bin/python -m pip install -r requirements-mcp.txt
```

In an MCP client supporting local stdio, configure the absolute Python executable, script and evidence path. Replace the placeholders; the evidence filename is printed in steps 1/2.

```json
{"mcpServers":{"nwca-research":{"command":"ABSOLUTE_PATH_TO_VENV_PYTHON","args":["ABSOLUTE_PATH_TO/evidence_mcp.py","--evidence","ABSOLUTE_PATH_TO/evidence/property-REQUEST_ID.json"]}}}
```

The enclosing configuration varies by client. Reconnect after selecting a different evidence file. Ask the agent to call `evidence_scope`, then `read_research_evidence`. Both tools only read the owner-selected snapshot. They cannot buy data or change the search location. Use AGENT-INSTRUCTIONS.md for interpretation boundaries.

## 4. Make one authorized live request

Subscribe to the corresponding RapidAPI product and set your own `RAPIDAPI_KEY` privately in your terminal environment. Do not paste it into chat. Property requests consume your plan allowance; economic analytics are advertised at $0.01 per successful analysis, with applicable platform fees. Check the current plan before running.

Property subscription: https://rapidapi.com/NWCA/api/property-comparable-sales/pricing
Economic subscription: https://rapidapi.com/NWCA/api/us-inflation-jobs-and-interest-rate-trends/pricing

```sh
python workflow.py property --live --allow-billable-request
python workflow.py economic --live --allow-billable-request
```

Run only the workflow you authorize. Each command makes one request, with no automatic retry. Property requests SW1A1AA, months=24, limit=3. Economic requests payroll_employment, window=12: compare monthly jobs added with its returned median, not employment stock. Inspect subscription usage after a timeout before retrying. Neither command buys a PDF or signs a USDC payment.

These live routes differ from the free samples. Never treat sample acceptance values as expected live results.

For an agent that needs to choose locations or indicators itself, connect the hosted MCP with its own subscribed X-RapidAPI-Key:

- Property: https://api.nwc-advisory.com/mcp
- Economic: https://api.nwc-advisory.com/economic-data/mcp

Use a client that supports private custom headers. Paid tools consume the connected allowance. A directory listing does not automatically install these connections.

## Discovery and billing alternatives

- Property Actor: https://apify.com/nwca/nwca-recorded-property-sales
- Economic Actor: https://apify.com/nwca/us-economic-trends
- Apify connection/configurator: https://mcp.apify.com (add the exact Actor and authorize your account; platform charges may apply).
- Property payment walkthrough: https://api.nwc-advisory.com/tutorials/uk-house-prices-api.html

Direct Actor selection avoids depending on search rank. Directory approval and agent-search eligibility are separate; no automatic discovery is promised.

## Acceptance and measurement

Run `python test_workflows.py` to verify both bundled samples, evidence preservation and the billable-request guard. This test does not run a language model or spend money. It also checks the local MCP tools if the MCP dependency is installed.

Optional: append `--events local-events.jsonl` to record local completion timestamps, random request IDs, mode and duration. Events contain no keys, query values or customer identities, and are not sent anywhere. Sample events are not customer adoption; a live HTTP success is not proof of settled revenue.

Feedback: https://github.com/Tianning-lab/property-comps-mcp-server/issues/new?template=integration-feedback.yml
Include client/framework, workflow, mode, request ID and error status; never keys, wallet secrets or sensitive property/customer data. State whether this was your first successful external integration and whether you used it again.

Published code is MIT licensed. Hosted API access and source-data terms are separate.
