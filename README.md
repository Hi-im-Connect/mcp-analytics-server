# MCP Analytics Server

Ask Claude questions about your website analytics in plain English.

```
"What are my top 10 pages this month?"
"Where is my traffic coming from?"
"Which age group converts best?"
"Give me a full analytics summary"
```

## Features

- **Google Analytics 4** — connects to your real GA4 property
- **Demo mode** — works immediately without any GA setup (realistic mock data)
- **4 tools**: page views, traffic sources, demographics, full summary

## Quick Start (Demo Mode)

```bash
pip install mcp
DEMO_MODE=1 python3 server.py
```

## Claude Desktop Config

```json
{
  "mcpServers": {
    "analytics": {
      "command": "python3",
      "args": ["/path/to/mcp-analytics-server/server.py"],
      "env": {
        "GOOGLE_ANALYTICS_PROPERTY_ID": "123456789",
        "GOOGLE_APPLICATION_CREDENTIALS": "/path/to/service-account.json"
      }
    }
  }
}
```

## Google Analytics 4 Setup

1. Create a service account in Google Cloud Console
2. Enable the GA4 Data API
3. Grant the service account "Viewer" access to your GA4 property
4. Download the service account JSON key
5. Set `GOOGLE_APPLICATION_CREDENTIALS` to the JSON file path
6. Set `GOOGLE_ANALYTICS_PROPERTY_ID` to your property ID (numbers only)

```bash
pip install google-analytics-data google-auth
```

## License

MIT
