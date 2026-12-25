# NWCA Property Comps for Claude Code

Four read-only tools for recorded sales across 16 configured markets. Requires your own Property Comparable Sales subscription on RapidAPI for live data.

In Claude Code:

```text
/plugin marketplace add Tianning-lab/property-comps-mcp-server
/plugin install nwca-property-comps@nwca-property-tools
```

Configure `rapidapi_key` in Claude Code's plugin configuration prompt. It is a sensitive field stored through the client's credential mechanism. Never paste the key into a conversation or commit it. Restart the session if the plugin is not yet loaded.

Try: "Find three recorded sales in Dubai Marina over the last 24 months. Check coverage first and preserve the source currency and dates."

Or invoke `/nwca-property-comps:property-evidence` with your research question.

This is an NWCA-maintained GitHub marketplace, not an official Anthropic directory listing. Claude web/ChatGPT remote connectors have different authentication requirements; this package is for Claude Code. Live calls use your RapidAPI allowance; no wallet payments occur here.

Documentation: https://api.nwc-advisory.com/tutorials/claude-property-data.html

Support: https://github.com/Tianning-lab/property-comps-mcp-server/issues

Privacy: https://nwc-advisory.com/legal/privacy.html

Data flow: tool arguments and your key are sent to NWCA's HTTPS MCP endpoint. Live requests are forwarded to the Property Comparable Sales RapidAPI host; results return to your client. Only the selected tool arguments are required; do not submit private customer records. The publisher's existing privacy policy needs a connector-specific update before official directory submission.

License: MIT for integration code; subscription and source terms govern data.
