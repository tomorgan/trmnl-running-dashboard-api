# TRMNL Running Dashboard MCP Server

A Model Context Protocol (MCP) server that exposes running and nutrition data from the TRMNL Running Dashboard Azure Functions API.

## Overview

This MCP server provides three tools:
1. **get_running_data** - Get current week's running progress, training plan, and weather
2. **get_nutrition_data** - Get comprehensive activity history for nutritional planning
3. **update_weekly_plan** - Replace the seven-day training plan on the dashboard

## Prerequisites

- Python 3.10 or higher
- Azure Function App deployed with running-data, nutrition-data and weekly-plan endpoints
- Azure Function Key for authentication

## Installation

### 1. Install Python Dependencies

```bash
# From the project directory
pip install -r mcp_requirements.txt
```

Or install packages individually:
```bash
pip install httpx mcp
```

### 2. Set Environment Variables

Create a `.env` file or set environment variables:

```bash
# Windows (PowerShell)
$env:AZURE_FUNCTION_BASE_URL="https://your-app-name.azurewebsites.net"
$env:AZURE_FUNCTION_KEY="your-function-key"

# Linux/Mac (bash)
export AZURE_FUNCTION_BASE_URL="https://your-app-name.azurewebsites.net"
export AZURE_FUNCTION_KEY="your-function-key"
```

**Required Variables:**
- `AZURE_FUNCTION_BASE_URL` - Base URL of your Azure Function App (without trailing slash)
- `AZURE_FUNCTION_KEY` - Function key for authentication

## Usage

### Running the MCP Server Directly

```bash
python mcp_server.py
```

The server runs on stdio and waits for MCP protocol messages.

### Testing with MCP Inspector

Install the MCP Inspector for testing:
```bash
npm install -g @modelcontextprotocol/inspector
```

Test your server:
```bash
mcp-inspector python mcp_server.py
```

## Claude Desktop Configuration

To use this MCP server with Claude Desktop, add it to your Claude configuration:

### Windows
Edit: `%APPDATA%\Claude\claude_desktop_config.json`

### macOS
Edit: `~/Library/Application Support/Claude/claude_desktop_config.json`

### Configuration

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

**Important:** 
- Use absolute path to `mcp_server.py`
- On Windows, use double backslashes `\\` or forward slashes `/`
- Replace `your-app-name` and `your-function-key` with your actual values

### Restart Claude Desktop

After updating the configuration, restart Claude Desktop for changes to take effect.

## Available Tools

### 1. get_running_data

Get current week's running dashboard data.

**Parameters:** None

**Returns:**
- Weekly miles run vs target
- Event countdown
- Daily training plan with completion status
- Weather forecasts
- Motivational quote

**Example Usage in Claude:**
```
Can you get my running data for this week?
```

### 2. get_nutrition_data

Get comprehensive activity history for nutrition planning.

**Parameters:**
- `days` (optional): Number of days to look back (1-90, default: 30)

**Returns:**
- Summary statistics (total distance, calories, elevation)
- Weekly and daily averages
- Activity type breakdowns
- Individual activity details with HR, pace, suffer scores
- Both metric and imperial units

**Example Usage in Claude:**
```
Can you get my nutrition data for the last 30 days?

Can you get my nutrition data for the last 7 days?

Can you analyze my training load over the past 90 days?
```

### 3. update_weekly_plan

Replace the weekly training plan shown on the display. See [WEEKLY-PLAN-ENDPOINT.md](WEEKLY-PLAN-ENDPOINT.md).

**Parameters (all required):**
- `monday` to `sunday`: a short workout label for each day

**Returns:** the plan as saved, or the reason it was rejected (the current plan is then kept).

**Example Usage in Claude:**
```
Put this week's plan on my dashboard: rest Monday, speed Tuesday, ...
```

## Response Format

The server returns formatted markdown text with:
- Clear section headers
- Bulleted lists for easy reading
- Activity completion indicators (✓ completed, ○ pending)
- Weather information when available
- Comprehensive metrics in both metric and imperial units

## Troubleshooting

### Server doesn't start in Claude Desktop

1. Check Claude Desktop logs:
   - Windows: `%APPDATA%\Claude\logs`
   - macOS: `~/Library/Logs/Claude`

2. Verify Python path:
   ```bash
   which python  # Linux/Mac
   where python  # Windows
   ```

3. Test manually:
   ```bash
   python mcp_server.py
   ```
   Server should start without errors and wait for input.

### "Configuration missing" error

Ensure environment variables are set in the Claude config:
```json
"env": {
  "AZURE_FUNCTION_BASE_URL": "https://your-app-name.azurewebsites.net",
  "AZURE_FUNCTION_KEY": "your-actual-function-key"
}
```

### HTTP errors

- **401 Unauthorized**: Check your function key is correct
- **404 Not Found**: Verify the base URL and that endpoints are deployed
- **500 Server Error**: Check Azure Function logs for issues

### Timeout errors

- Default timeout is 30 seconds
- If requesting 90 days with many activities, consider shorter periods
- Check Azure Function is responding quickly

## Development

### Testing Locally

```bash
# Set environment variables
export AZURE_FUNCTION_BASE_URL="https://your-app.azurewebsites.net"
export AZURE_FUNCTION_KEY="your-key"

# Run with MCP inspector
mcp-inspector python mcp_server.py
```

### Modifying the Server

The server code is in `mcp_server.py`:
- `handle_list_tools()` - Define available tools
- `handle_call_tool()` - Handle tool execution
- `format_running_data()` - Format running data response
- `format_nutrition_data()` - Format nutrition data response

After changes, restart Claude Desktop to pick up updates.

## Security Notes

⚠️ **Protect your credentials:**
- Never commit configuration files with keys to version control
- Use environment variables for sensitive data
- Rotate function keys regularly
- Restrict function key access appropriately

## Architecture

```
┌─────────────────┐
│ Claude Desktop  │
└────────┬────────┘
         │ stdio (MCP Protocol)
         │
┌────────▼────────┐
│   MCP Server    │
│  (mcp_server.py)│
└────────┬────────┘
         │ HTTPS
         │
┌────────▼────────┐
│ Azure Functions │
│  - running-data │
│  - nutrition-data│
└────────┬────────┘
         │ HTTPS
         │
┌────────▼────────┐
│   Strava API    │
└─────────────────┘
```

## Related Documentation

- [NUTRITION-ENDPOINT.md](NUTRITION-ENDPOINT.md) - Nutrition endpoint API reference
- [README.md](README.md) - Azure Functions documentation
- [MCP Documentation](https://modelcontextprotocol.io) - Model Context Protocol specification

## Version History

- **v1.0.0** (2026-01-20): Initial release
  - get_running_data tool
  - get_nutrition_data tool with configurable days parameter
  - Formatted markdown responses
  - Comprehensive error handling

## License

MIT
