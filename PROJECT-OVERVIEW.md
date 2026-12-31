# Project Overview: TRMNL Running Dashboard with MCP Integration

## What This Project Does

This project provides a comprehensive running and fitness data API built on Azure Functions, with a Model Context Protocol (MCP) server for conversational AI access through Claude Desktop.

## Architecture

```
┌─────────────────┐
│ TRMNL Display   │ ← Original use case: e-ink dashboard
└────────┬────────┘
         │
         │ HTTPS (REST)
         │
┌────────▼──────────────────┐
│  Azure Function App       │
│  ┌─────────────────────┐  │
│  │ /api/running-data   │  │ ← Weekly running dashboard
│  ├─────────────────────┤  │
│  │ /api/nutrition-data │  │ ← Comprehensive fitness history
│  ├─────────────────────┤  │
│  │ /api/weekly-plan    │  │ ← Updates the training plan
│  ├─────────────────────┤  │
│  │ /api/health         │  │ ← Health check
│  └─────────────────────┘  │
└────────┬──────────────────┘
         │
         │ HTTPS
         │
         ├──────────────────────┬─────────────────────┐
         │                      │                     │
┌────────▼────────┐  ┌──────────▼────────┐  ┌────────▼────────┐
│   Strava API    │  │ OpenWeather API   │  │  Configuration  │
│  (Activities)   │  │   (Forecasts)     │  │  (Env Vars)     │
└─────────────────┘  └───────────────────┘  └─────────────────┘

         ▲
         │ HTTPS (via MCP Server)
         │
┌────────┴────────┐
│  MCP Server     │ ← New: Conversational AI access
│  (mcp_server.py)│
└────────┬────────┘
         │
         │ stdio (MCP Protocol)
         │
┌────────▼────────┐
│ Claude Desktop  │ ← Chat interface to your data
│  (MCP Client)   │
└─────────────────┘
```

## Components

### 1. Azure Functions API (Production)

**Four HTTP endpoints:**

#### `/api/running-data`
- **Purpose**: Weekly running dashboard for TRMNL e-ink display
- **Returns**: Current week's miles, progress, training plan, weather, quote
- **Use Case**: Display on physical device

#### `/api/nutrition-data` ⭐ NEW
- **Purpose**: Comprehensive activity data for nutrition systems
- **Parameters**: `days` (1-90, default 30)
- **Returns**: Detailed metrics including:
  - Distance, duration, elevation, calories
  - Heart rate, cadence, suffer scores
  - Activity type breakdowns
  - Weekly/daily averages
  - Individual activity details
- **Use Case**: Nutritional recommendation algorithms

#### `/api/weekly-plan` (POST)
- **Purpose**: Replace the seven-day training plan on the display
- **Body**: JSON array of seven days, Monday to Sunday
- **Storage**: Blob in the app's storage account, with the `WEEKLY_PLAN` setting as a fallback

#### `/api/health`
- **Purpose**: Health check
- **Returns**: Status and timestamp

### 2. MCP Server (New) ⭐

**File**: `mcp_server.py`

**Purpose**: Expose Azure Function data via Model Context Protocol for conversational AI access

**Features:**
- Three tools: `get_running_data`, `get_nutrition_data` and `update_weekly_plan`
- Clean markdown formatting of responses
- Async HTTP calls to Azure Functions
- Error handling and logging
- Configurable via environment variables

**Integration**: Works with Claude Desktop and other MCP clients

### 3. Data Sources

#### Strava API
- OAuth 2.0 authentication with auto-refresh
- Activity data (runs, rides, swims, etc.)
- Performance metrics (distance, pace, elevation, HR)
- Calories and suffer scores

#### OpenWeatherMap API
- Daily forecasts (16 days)
- Temperature and conditions
- Morning weather for training plan

## Key Features

### For TRMNL Display
- ✅ Weekly running progress tracking
- ✅ Event countdown
- ✅ Daily training plan with weather
- ✅ Motivational quotes
- ✅ Progress visualization

### For Nutrition Systems
- ✅ Comprehensive activity history (1-90 days)
- ✅ Calorie burn data
- ✅ Training load indicators (suffer scores)
- ✅ Activity type analysis
- ✅ Heart rate and pace metrics
- ✅ Weekly/daily averages

### For Conversational AI (Claude)
- ✅ Natural language queries about training
- ✅ AI-powered nutrition recommendations
- ✅ Training load analysis
- ✅ Pattern recognition and insights
- ✅ Weather forecasts for planned workouts

## Project History

### Phase 1: Original API (Already in Production)
- Azure Functions setup
- Strava integration
- Weather integration
- Running data endpoint
- TRMNL dashboard integration

### Phase 2: Nutrition Endpoint ⭐ NEW
**Files Modified:**
- `function_app.py` - Added nutrition endpoint
- `strava_client.py` - Added detailed activity fetching
- `utils.py` - Enhanced pace calculation (metric support)
- `README.md` - Updated documentation

**Files Created:**
- `NUTRITION-ENDPOINT.md` - API documentation
- `NUTRITION-QUICKSTART.md` - Integration examples
- `IMPLEMENTATION-SUMMARY.md` - Technical details
- `tests/test_nutrition_endpoint.py` - Test suite

### Phase 3: MCP Server ⭐ NEW
**Files Created:**
- `mcp_server.py` - MCP server implementation
- `mcp_requirements.txt` - Python dependencies
- `MCP-INSTALLATION.md` - Setup guide
- `MCP-QUICKSTART.md` - Quick reference
- `MCP-SERVER.md` - Complete documentation
- `claude_desktop_config.example.json` - Config template
- `tests/test_mcp_server.py` - Test suite

### Phase 4: Weekly Plan Updates
**Files Modified:**
- `function_app.py` - Added weekly-plan endpoint
- `mcp_server.py` - Added update_weekly_plan tool

**Files Created:**
- `plan_store.py` - Plan validation and storage
- `WEEKLY-PLAN-ENDPOINT.md` - API documentation
- `tests/test_weekly_plan_endpoint.py`, `tests/test_mcp_weekly_plan.py` - Test suites

## Use Cases

### 1. TRMNL E-ink Display (Original)
```
Physical Device → /api/running-data → Display weekly progress
```

### 2. Nutrition Recommendation System (New)
```
Nutrition App → /api/nutrition-data → Calculate caloric needs
```

### 3. Conversational AI Analysis (New)
```
User asks Claude → MCP Server → Azure Functions → AI insights
```

**Example conversations:**
- "Based on my last 30 days, should I increase my weekly mileage?"
- "What's my calorie expenditure this week?"
- "Am I overtraining? Check my suffer scores"
- "What's the weather for my long run on Saturday?"

## Data Flow

### Running Data Flow
```
1. User asks Claude: "What's my running progress?"
2. MCP Server calls: GET /api/running-data
3. Azure Function:
   - Calculates week start
   - Fetches runs from Strava
   - Gets weather from OpenWeather
   - Applies training schedule
   - Selects daily quote
4. Returns formatted response
5. Claude displays in conversation
```

### Nutrition Data Flow
```
1. User asks Claude: "Show me my nutrition data for 30 days"
2. MCP Server calls: GET /api/nutrition-data?days=30
3. Azure Function:
   - Fetches 30 days of activities from Strava
   - Calculates summary statistics
   - Aggregates by activity type
   - Computes averages
   - Formats both metric and imperial
4. Returns comprehensive response
5. Claude analyzes and provides insights
```

## Security

### Environment Variables Required

**For Azure Functions:**
- `STRAVA_CLIENT_ID` - Strava API client ID
- `STRAVA_CLIENT_SECRET` - Strava API client secret
- `STRAVA_REFRESH_TOKEN` - OAuth refresh token
- `OPENWEATHER_API_KEY` - Weather API key
- `WEATHER_LAT` - Location latitude
- `WEATHER_LON` - Location longitude
- `NEXT_EVENT_NAME` - Race/event name
- `NEXT_EVENT_DATE` - Event date (ISO format)

**For MCP Server:**
- `AZURE_FUNCTION_BASE_URL` - Azure Function App URL
- `AZURE_FUNCTION_KEY` - Function key for authentication

### Authentication Flow
```
MCP Server → Function Key → Azure Functions → OAuth Token → Strava API
```

## Deployment

### Azure Functions
```bash
func azure functionapp publish <your-app-name>
```

### MCP Server
1. Install dependencies: `pip install httpx mcp`
2. Configure Claude Desktop
3. Restart Claude

## Documentation Index

### API Documentation
- **README.md** - Main project documentation
- **NUTRITION-ENDPOINT.md** - Nutrition API reference
- **NUTRITION-QUICKSTART.md** - Integration examples
- **WEEKLY-PLAN-ENDPOINT.md** - Weekly plan API reference

### MCP Documentation
- **MCP-INSTALLATION.md** - Setup instructions ⭐ START HERE
- **MCP-QUICKSTART.md** - Quick reference
- **MCP-SERVER.md** - Complete MCP docs

### Implementation Details
- **IMPLEMENTATION-SUMMARY.md** - Technical changes
- **AZURE-DEPLOYMENT.md** - Azure deployment guide
- **LOCAL-TESTING.md** - Local development

## Next Steps

### To Use with TRMNL Display
Already working! No changes needed.

### To Use with Nutrition Systems
1. Call `/api/nutrition-data?code=<key>&days=30`
2. Parse JSON response
3. Use data for recommendations

### To Use with Claude Desktop
1. Follow [MCP-INSTALLATION.md](MCP-INSTALLATION.md)
2. Install: `pip install httpx mcp`
3. Configure Claude Desktop
4. Restart Claude
5. Start chatting!

## Technologies Used

- **Backend**: Python 3.9+, Azure Functions
- **APIs**: Strava API v3, OpenWeatherMap API
- **MCP**: Model Context Protocol v1.0
- **Client**: Claude Desktop (MCP client)
- **Protocol**: HTTP REST, stdio (MCP)
- **Format**: JSON (API), Markdown (MCP)

## Benefits

### For Runners
- 📊 Track weekly running progress on e-ink display
- 🥗 Get AI-powered nutrition recommendations
- 💬 Chat naturally with Claude about your training
- 📈 Analyze patterns and trends in your fitness data
- 🎯 Make data-driven training decisions

### Technical Benefits
- ☁️ Serverless architecture (low cost, high reliability)
- 🔄 Auto-refreshing OAuth tokens (no manual refresh)
- 🔒 Secure API authentication
- 📝 Comprehensive documentation
- 🧪 Tested and validated code
- 🤖 Modern AI integration (MCP)

## Project Status

✅ **Phase 1**: Azure Functions API - PRODUCTION  
✅ **Phase 2**: Nutrition Endpoint - COMPLETE  
✅ **Phase 3**: MCP Server - COMPLETE  
✅ **Phase 4**: Weekly Plan Updates - COMPLETE  

**Ready to deploy and use!**
