# MCP Server Quick Start

## 1. Install Dependencies

```bash
pip install httpx mcp
```

## 2. Get Your Azure Function Details

You need:
- **Base URL**: `https://your-function-app-name.azurewebsites.net`
- **Function Key**: Get from Azure Portal → Function App → App Keys

## 3. Configure Claude Desktop

### Find your config file:
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

### Add this configuration:

```json
{
  "mcpServers": {
    "trmnl-running-dashboard": {
      "command": "python",
      "args": ["D:\\code\\trmnl-running-dashboard-api\\mcp_server.py"],
      "env": {
        "AZURE_FUNCTION_BASE_URL": "https://your-app-name.azurewebsites.net",
        "AZURE_FUNCTION_KEY": "your-function-key"
      }
    }
  }
}
```

**Replace:**
- `D:\\code\\trmnl-running-dashboard-api\\mcp_server.py` with your actual path
- `your-app-name` with your Azure Function App name
- `your-function-key` with your actual function key

**Note:** On Windows, use `\\` or `/` in paths, not single `\`

## 4. Restart Claude Desktop

Close and reopen Claude Desktop to load the new server.

## 5. Test It!

In Claude Desktop, try:

```
Can you get my running data for this week?
```

```
Can you get my nutrition data for the last 30 days?
```

```
Can you analyze my training load over the past 7 days?
```

## Troubleshooting

### Server not appearing in Claude
1. Check logs: `%APPDATA%\Claude\logs` (Windows) or `~/Library/Logs/Claude` (macOS)
2. Verify Python path: `where python` (Windows) or `which python` (Mac)
3. Test server manually: `python mcp_server.py`

### "Configuration missing" error
Make sure `AZURE_FUNCTION_BASE_URL` and `AZURE_FUNCTION_KEY` are set in the config's `env` section.

### Connection errors
- Verify your function key is correct
- Check your Azure Function App is running
- Ensure endpoints are deployed: `/api/running-data`, `/api/nutrition-data` and `/api/weekly-plan`

## What You Can Do

### Running Data
- View weekly progress
- See training plan
- Check weather forecasts
- Get motivational quotes

### Nutrition Data
- Analyze activity history (1-90 days)
- View calorie expenditure
- Check training load (suffer scores)
- See activity type breakdowns
- Review heart rate data
- Get pace/speed metrics

### Weekly Plan
- Replace the seven-day training plan on the display

## Examples

### Basic queries:
- "What's my running progress this week?"
- "Show me my nutrition data for the last week"
- "How many calories have I burned in the past 30 days?"

### Analysis queries:
- "Based on my last 30 days of activities, what should my calorie intake be?"
- "Am I overtraining? Check my suffer scores for the past 2 weeks"
- "What's my average weekly mileage over the past 60 days?"
- "Show me all my activities with high suffer scores this month"

### Planning queries:
- "What's my training plan for this week?"
- "What's the weather forecast for my planned runs?"
- "Should I add more rest days based on my recent training load?"

## Full Documentation

See [MCP-SERVER.md](MCP-SERVER.md) for complete documentation.
