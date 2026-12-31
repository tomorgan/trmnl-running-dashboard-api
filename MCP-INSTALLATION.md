# MCP Server Installation & Setup Guide

## Quick Overview

You now have an MCP (Model Context Protocol) server that exposes your Azure Function endpoints to Claude Desktop and other MCP clients!

## What Was Created

### 1. **mcp_server.py** - The MCP Server
- Implements MCP protocol over stdio
- Exposes 3 tools: `get_running_data`, `get_nutrition_data` and `update_weekly_plan`
- Calls your Azure Function endpoints via HTTP
- Formats responses in clean markdown

### 2. **Documentation**
- **MCP-QUICKSTART.md** - Fast setup guide
- **MCP-SERVER.md** - Complete documentation
- **claude_desktop_config.example.json** - Config template

### 3. **Testing**
- **tests/test_mcp_server.py** - Validation tests
- **mcp_requirements.txt** - Python dependencies

## Installation Steps

### Step 1: Install Python Dependencies

```powershell
# From the project directory
pip install httpx mcp
```

Or install from requirements file:
```powershell
pip install -r mcp_requirements.txt
```

### Step 2: Test the Server

```powershell
cd D:\code\trmnl-running-dashboard-api
$env:PYTHONPATH = "D:\code\trmnl-running-dashboard-api"
python tests\test_mcp_server.py
```

You should see all tests pass ✓ (Run this file directly as shown: under `pytest`, `test_tool_listing` fails because it needs an async plugin.)

### Step 3: Configure Claude Desktop

1. **Find your Claude config file:**
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
   - Location: `C:\Users\<YourUsername>\AppData\Roaming\Claude\claude_desktop_config.json`

2. **Edit the config file** (create if it doesn't exist):

```json
{
  "mcpServers": {
    "trmnl-running-dashboard": {
      "command": "python",
      "args": ["D:\\code\\trmnl-running-dashboard-api\\mcp_server.py"],
      "env": {
        "AZURE_FUNCTION_BASE_URL": "https://your-actual-app-name.azurewebsites.net",
        "AZURE_FUNCTION_KEY": "your-actual-function-key"
      }
    }
  }
}
```

3. **Replace the placeholders:**
   - `your-actual-app-name` - Your Azure Function App name
   - `your-actual-function-key` - Get from Azure Portal → Your Function App → App Keys

### Step 4: Restart Claude Desktop

Close and reopen Claude Desktop completely for the configuration to load.

### Step 5: Test It!

In Claude Desktop, try these queries:

```
Can you get my running data for this week?
```

```
Can you get my nutrition data for the last 30 days?
```

```
Based on my last 7 days of activities, what should my daily calorie intake be?
```

## Architecture

```
┌──────────────────┐
│  Claude Desktop  │
│   (MCP Client)   │
└─────────┬────────┘
          │
          │ stdio (MCP Protocol)
          │
┌─────────▼────────┐
│   mcp_server.py  │
│   (MCP Server)   │
└─────────┬────────┘
          │
          │ HTTPS (REST API)
          │
┌─────────▼────────┐
│ Azure Functions  │
│  /running-data   │
│  /nutrition-data │
│  /weekly-plan    │
└─────────┬────────┘
          │
          │ HTTPS
          │
┌─────────▼────────┐
│   Strava API     │
└──────────────────┘
```

## Available Tools

### 1. get_running_data
**What it does:** Gets your current week's running progress
**Returns:**
- Weekly miles vs target
- Event countdown
- Daily training plan with weather
- Completion status
- Motivational quote

**Example questions:**
- "What's my running progress this week?"
- "Show me my training plan for this week"
- "What's the weather forecast for my planned runs?"

### 2. get_nutrition_data
**What it does:** Gets comprehensive activity history for nutrition planning
**Parameters:** `days` (optional, 1-90, default: 30)
**Returns:**
- Summary statistics (distance, calories, elevation, time)
- Weekly and daily averages
- Activity type breakdowns (Run, Ride, Swim, etc.)
- Recent activities with detailed metrics
- Heart rate and suffer scores
- Pace and speed data

**Example questions:**
- "What's my nutrition data for the last 30 days?"
- "How many calories have I burned this week?"
- "Show me my activity history for the past 7 days"
- "Based on my last 30 days, how many calories should I eat?"
- "Am I overtraining? Check my suffer scores"
- "What's my average weekly mileage?"

### 3. update_weekly_plan
**What it does:** Replaces the seven-day training plan shown on the display
**Parameters:** `monday` to `sunday` (all required), a short workout label for each day
**Returns:** The plan as saved, or the reason it was rejected (the current plan is then kept)

**Example questions:**
- "Put this week's plan on my dashboard: rest Monday, speed session Tuesday, ..."

## Troubleshooting

### Server doesn't appear in Claude Desktop

1. **Check Claude logs:**
   - Windows: `%APPDATA%\Claude\logs`
   - Look for errors related to "trmnl-running-dashboard"

2. **Verify Python is accessible:**
   ```powershell
   where python
   ```
   Make sure it returns a valid path.

3. **Test manually:**
   ```powershell
   python D:\code\trmnl-running-dashboard-api\mcp_server.py
   ```
   Should start without errors (press Ctrl+C to stop).

4. **Check config file syntax:**
   - JSON must be valid (use a JSON validator)
   - Paths must use `\\` or `/` (not single `\`)
   - All quotes must be double quotes `"`

### "Configuration missing" error

Make sure both environment variables are set in the config:
```json
"env": {
  "AZURE_FUNCTION_BASE_URL": "https://...",
  "AZURE_FUNCTION_KEY": "..."
}
```

### HTTP 401 or 404 errors

- **401 Unauthorized**: Function key is incorrect
- **404 Not Found**: Check base URL or endpoints aren't deployed
- Verify in browser: `https://your-app.azurewebsites.net/api/health?code=your-key`

### Import errors when testing

Install missing dependencies:
```powershell
pip install httpx mcp
```

## What You Can Ask Claude

### Basic Queries
- "What's my running progress this week?"
- "Show me my recent activities"
- "How far have I run in the last month?"
- "What's my training plan for tomorrow?"

### Analysis Queries
- "Based on my last 30 days, am I training too hard?"
- "What's my average weekly mileage over the past 60 days?"
- "Show me all my high-intensity workouts this month"
- "How many rest days have I taken in the last 2 weeks?"

### Nutrition Queries
- "Based on my activity level, how many calories should I eat today?"
- "What's my daily calorie burn from activities?"
- "Should I increase my carb intake based on my recent training?"
- "Calculate my protein needs based on my activity level"

### Planning Queries
- "What's the weather for my planned runs this week?"
- "Based on my training load, should I add a rest day?"
- "Am I on track for my event in 8 weeks?"
- "What type of workout should I do tomorrow?"

## Advanced: Running Without Claude Desktop

You can also use the MCP server with:

### MCP Inspector (for debugging)
```powershell
npm install -g @modelcontextprotocol/inspector
mcp-inspector python mcp_server.py
```

### Other MCP Clients
Any MCP-compatible client can connect to this server using stdio transport.

## Security Best Practices

⚠️ **Important:**
- Never commit `claude_desktop_config.json` with real credentials
- Keep your function key secure
- Rotate function keys regularly in Azure Portal
- Consider using Azure Key Vault for production

## Getting Help

### Documentation
- **MCP-QUICKSTART.md** - Quick setup guide
- **MCP-SERVER.md** - Full documentation
- **NUTRITION-ENDPOINT.md** - API endpoint details
- **README.md** - Azure Functions info

### Testing
Run the test suite to verify everything works:
```powershell
python tests\test_mcp_server.py
```

### Logs
Check Claude Desktop logs if issues occur:
- Windows: `%APPDATA%\Claude\logs`
- macOS: `~/Library/Logs/Claude`

## Summary

You now have:
✅ MCP server that wraps your Azure Function APIs  
✅ Three tools: running data, nutrition data and weekly plan updates  
✅ Integration with Claude Desktop ready  
✅ Comprehensive documentation  
✅ Test suite for validation  

Next: Install dependencies, configure Claude Desktop, and start querying your data!
