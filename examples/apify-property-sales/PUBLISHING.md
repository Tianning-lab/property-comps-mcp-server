# Publisher setup and release gate

Status: local candidate, not deployed/published. The owner must log into Apify Console before account configuration can proceed.

1. Create a private Actor named `nwca-recorded-property-sales`, publisher NWCA. Upload this folder (including `.actor`) or configure its Git source subdirectory. Use 128 MB initially, max 256 MB, 90-second run timeout, no automatic restart and bounded concurrency during the pilot.
2. The accompanying MCP-server change adds a distinct `apify_actor_key` systemd credential, scoped to `/v1/comps` and markets `uk`/`dxb`; it retains the 25-record cap. Deploy it with a backup and regression checks only when the private Actor account is ready. Generate a fresh scoped secret; do not reuse the Glama credential or expose the internal gateway key.
3. Keep that credential in Apify's encrypted publisher environment as `NWCA_APIFY_TOKEN`. Never put it into buyer inputs, source, build arguments, public logs or an exported configuration. The Actor calls only `https://api.nwc-advisory.com/mcp`; buyers cannot change the target.
4. Configure PPE event `successful-query`, title `Successful property sales query`, description `One validated response containing 0–25 recorded sales for the requested location and period`, price **$0.01**. One query produces one dataset envelope. Disable extra synthetic/start/item fees and do not pass platform usage costs through to buyers if advertising an all-inclusive event price. The actor rejects live mode if the explicit event price differs from $0.01 or other events have positive prices.
5. Test in private owner runs: sample, England/Wales, Dubai, zero matches, invalid postcode, invalid market, limit 26, upstream failure and insufficient event budget. Verify returned `_meta.market`/currency before public launch. Runtime failure must not produce a data event. Dataset writes and billing are not a transaction: if a charge request fails after storage succeeds, inspect the run manually rather than auto-retrying; no auto restart is configured.
6. Inspect run memory/time/cost. PPE payout is documented as 80% of event revenue minus platform costs. At $0.01 there is $0.008 before those costs. Free-plan runs do not create seller revenue and still consume NWCA upstream resources. Decide free-user policy and operational rate limits before publication; no profitability is assumed.
7. Confirm Apify creator billing/payout details and required terms in the account. No paid plan or payout identity information has been supplied by this package.
8. Validate Actor/input/output/dataset schemas in Console, run the image, then publish to Store. Remove the README's unpublished-status sentence only after verifying the actual pricing panel. Search Store and Apify MCP for UK sold prices / Dubai recorded property sales; do not claim discoverability until indexed.

## Local checks

Use Python 3.13, install `requirements.txt` and `jsonschema`, then run `python -m unittest discover -s tests -v`. `python -m src` defaults to the bundled sample and uses local storage without requiring live credentials. Live production and actual charge tests require the private Apify deployment.

No production credentials are included. The root MCP-server change is prepared but must not be described as deployed until deployment is completed.
