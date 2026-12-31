#!/usr/bin/env python3
"""
MCP Server for TRMNL Running Dashboard API
Exposes running and nutrition data from Azure Functions via Model Context Protocol.
"""
import asyncio
import os
import logging
from typing import Any
import httpx
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("trmnl-mcp-server")

# Server instance
server = Server("trmnl-running-dashboard")

# Configuration from environment variables
AZURE_FUNCTION_BASE_URL = os.getenv("AZURE_FUNCTION_BASE_URL")
AZURE_FUNCTION_KEY = os.getenv("AZURE_FUNCTION_KEY")

if not AZURE_FUNCTION_BASE_URL or not AZURE_FUNCTION_KEY:
    logger.warning(
        "AZURE_FUNCTION_BASE_URL and AZURE_FUNCTION_KEY must be set in environment variables"
    )

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    """
    List available tools.
    Returns tools for reading running and nutrition data and updating the weekly plan.
    """
    return [
        Tool(
            name="get_running_data",
            description=(
                "Get current week's running dashboard data including weekly miles, "
                "target miles, event countdown, daily training plan with weather forecasts, "
                "and motivational quote. Perfect for tracking weekly running progress."
            ),
            inputSchema={
                "type": "object",
                "properties": {},
                "required": [],
            },
        ),
        Tool(
            name="get_nutrition_data",
            description=(
                "Get comprehensive activity history and fitness metrics for nutritional planning. "
                "Includes detailed data about activities over a configurable time period (1-90 days), "
                "with distance, duration, elevation, heart rate, calories, suffer scores, "
                "and activity type breakdowns. Returns weekly/daily averages and individual "
                "activity details in both metric and imperial units. Ideal for assessing "
                "caloric needs, recovery planning, and training load analysis."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "days": {
                        "type": "integer",
                        "description": "Number of days to look back for activity history (1-90, default: 30)",
                        "minimum": 1,
                        "maximum": 90,
                        "default": 30,
                    }
                },
                "required": [],
            },
        ),
        Tool(
            name="update_weekly_plan",
            description=(
                "Replace the seven-day training plan shown on the TRMNL running dashboard. "
                "Changes the live display, overwriting the whole current plan, so give all seven days "
                "and only use workouts the user has agreed to. Does not change the event, event date "
                "or mileage targets."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    day: {
                        "type": "string",
                        "minLength": 1,
                        "description": (
                            f"Workout for {day.capitalize()}: a short label that fits an "
                            "e-ink screen, e.g. 'Easy 3 & Strides' or 'Rest Day'"
                        ),
                    }
                    for day in DAYS
                },
                "required": DAYS,
                "additionalProperties": False,
            },
        ),
    ]


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """
    Handle tool execution requests.
    Calls the appropriate Azure Function endpoint and returns formatted results.
    """
    if not AZURE_FUNCTION_BASE_URL or not AZURE_FUNCTION_KEY:
        return [
            TextContent(
                type="text",
                text="Error: Azure Function configuration missing. Please set AZURE_FUNCTION_BASE_URL and AZURE_FUNCTION_KEY environment variables.",
            )
        ]

    try:
        # Send the key as a header, not in the URL: httpx logs every request URL
        headers = {"x-functions-key": AZURE_FUNCTION_KEY}
        async with httpx.AsyncClient(timeout=30.0, headers=headers) as client:
            if name == "get_running_data":
                # Call running-data endpoint
                url = f"{AZURE_FUNCTION_BASE_URL}/api/running-data"
                
                logger.info(f"Calling running-data endpoint")
                response = await client.get(url)
                response.raise_for_status()
                data = response.json()
                
                # Format response for better readability
                formatted_text = format_running_data(data)
                
                return [
                    TextContent(
                        type="text",
                        text=formatted_text,
                    )
                ]
                
            elif name == "get_nutrition_data":
                # Call nutrition-data endpoint
                days = arguments.get("days", 30)
                url = f"{AZURE_FUNCTION_BASE_URL}/api/nutrition-data"
                params = {"days": days}
                
                logger.info(f"Calling nutrition-data endpoint with days={days}")
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()
                
                # Format response for better readability
                formatted_text = format_nutrition_data(data)
                
                return [
                    TextContent(
                        type="text",
                        text=formatted_text,
                    )
                ]
                
            elif name == "update_weekly_plan":
                missing = [day for day in DAYS if day not in arguments]
                if missing:
                    return [
                        TextContent(
                            type="text",
                            text=f"Error: Missing days: {', '.join(missing)}. The plan was not changed.",
                        )
                    ]
                
                # Post to weekly-plan endpoint
                url = f"{AZURE_FUNCTION_BASE_URL}/api/weekly-plan"
                plan = [{"day": day.capitalize(), "workout": arguments[day]} for day in DAYS]
                
                logger.info("Calling weekly-plan endpoint")
                response = await client.post(url, json=plan)
                response.raise_for_status()
                data = response.json()
                
                return [
                    TextContent(
                        type="text",
                        text=format_saved_plan(data),
                    )
                ]
            else:
                return [
                    TextContent(
                        type="text",
                        text=f"Unknown tool: {name}",
                    )
                ]
                
    except httpx.HTTPStatusError as e:
        error_msg = f"HTTP error calling Azure Function: {e.response.status_code} - {e.response.text}"
        logger.error(error_msg)
        return [
            TextContent(
                type="text",
                text=f"Error: {error_msg}",
            )
        ]
    except httpx.RequestError as e:
        error_msg = f"Request error calling Azure Function: {str(e)}"
        logger.error(error_msg)
        return [
            TextContent(
                type="text",
                text=f"Error: {error_msg}",
            )
        ]
    except Exception as e:
        error_msg = f"Unexpected error: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return [
            TextContent(
                type="text",
                text=f"Error: {error_msg}",
            )
        ]


def format_running_data(data: dict) -> str:
    """Format running data response for readability."""
    lines = []
    lines.append("# Weekly Running Dashboard")
    lines.append("")
    
    # Summary
    lines.append("## This Week's Progress")
    lines.append(f"- **Miles Run**: {data.get('weekly_miles', 0)} / {data.get('target_miles', 0)} miles")
    lines.append(f"- **Progress**: {data.get('progress_percentage', 0)}%")
    lines.append(f"- **Event**: {data.get('event_name', 'N/A')} ({data.get('weeks_until_event', 0)} weeks away)")
    lines.append("")
    
    # Quote
    if data.get('quote'):
        lines.append("## Daily Quote")
        lines.append(f"> {data['quote']}")
        lines.append("")
    
    # Weekly Plan
    if data.get('has_weekly_plan') and data.get('weekly_plan'):
        lines.append("## Weekly Training Plan")
        for day in data['weekly_plan']:
            status = "✓" if day.get('completed') else "○"
            day_name = day.get('day_short', day.get('day', ''))
            workout = day.get('workout', 'Rest')
            
            line = f"- {status} **{day_name}**: {workout}"
            
            # Add run details if completed
            if day.get('completed'):
                distance = day.get('distance_miles', 0)
                pace = day.get('pace_per_mile', 'N/A')
                line += f" ({distance:.1f} mi @ {pace} pace)"
            
            # Add weather if available
            if day.get('weather'):
                weather = day['weather']
                temp = weather.get('temp_morning')
                desc = weather.get('description', '')
                if temp is not None:
                    line += f" | {temp}°F, {desc}"
            
            lines.append(line)
        lines.append("")
    
    return "\n".join(lines)


def format_saved_plan(data: dict) -> str:
    """Format the weekly-plan response as a confirmation."""
    lines = ["Weekly plan saved. The display shows it at its next refresh.", ""]
    for day in data["weekly_plan"]:
        lines.append(f"- **{day['day']}**: {day['workout']}")
    return "\n".join(lines)


def format_nutrition_data(data: dict) -> str:
    """Format nutrition data response for readability."""
    lines = []
    lines.append("# Activity & Nutrition Data")
    lines.append("")
    
    # Period
    period = data.get('period', {})
    lines.append(f"**Period**: {period.get('start_date')} to {period.get('end_date')} ({period.get('days')} days)")
    lines.append("")
    
    # Summary Statistics
    summary = data.get('summary', {})
    lines.append("## Summary Statistics")
    lines.append(f"- **Total Activities**: {summary.get('total_activities', 0)}")
    lines.append(f"- **Total Distance**: {summary.get('total_distance_km', 0)} km ({summary.get('total_distance_miles', 0)} mi)")
    lines.append(f"- **Total Moving Time**: {summary.get('total_moving_time_hours', 0)} hours")
    lines.append(f"- **Total Elevation**: {summary.get('total_elevation_meters', 0)} m ({summary.get('total_elevation_feet', 0)} ft)")
    
    if summary.get('total_calories'):
        lines.append(f"- **Total Calories**: {summary['total_calories']:,}")
    if summary.get('average_heartrate'):
        lines.append(f"- **Average Heart Rate**: {summary['average_heartrate']} bpm")
    if summary.get('total_suffer_score'):
        lines.append(f"- **Total Suffer Score**: {summary['total_suffer_score']}")
    lines.append("")
    
    # Weekly Averages
    weekly = data.get('weekly_averages', {})
    lines.append("## Weekly Averages")
    lines.append(f"- **Activities per Week**: {weekly.get('activities_per_week', 0)}")
    lines.append(f"- **Distance per Week**: {weekly.get('distance_km_per_week', 0)} km ({weekly.get('distance_miles_per_week', 0)} mi)")
    lines.append(f"- **Moving Time per Week**: {weekly.get('moving_time_hours_per_week', 0)} hours")
    if weekly.get('calories_per_week'):
        lines.append(f"- **Calories per Week**: {weekly['calories_per_week']:,}")
    lines.append("")
    
    # Daily Averages
    daily = data.get('daily_averages', {})
    lines.append("## Daily Averages")
    lines.append(f"- **Activities per Day**: {daily.get('activities_per_day', 0)}")
    lines.append(f"- **Distance per Day**: {daily.get('distance_km_per_day', 0)} km ({daily.get('distance_miles_per_day', 0)} mi)")
    if daily.get('calories_per_day'):
        lines.append(f"- **Calories per Day**: {daily['calories_per_day']:,}")
    lines.append("")
    
    # Activity Types Breakdown
    activity_types = data.get('activity_types', {})
    if activity_types:
        lines.append("## Activity Types Breakdown")
        for activity_type, stats in activity_types.items():
            lines.append(f"### {activity_type}")
            lines.append(f"- Count: {stats.get('count', 0)}")
            lines.append(f"- Distance: {stats.get('total_distance_km', 0)} km ({stats.get('total_distance_miles', 0)} mi)")
            lines.append(f"- Time: {stats.get('total_moving_time_hours', 0)} hours")
            if stats.get('total_calories'):
                lines.append(f"- Calories: {stats['total_calories']:,}")
            lines.append("")
    
    # Recent Activities (last 5)
    activities = data.get('activities', [])
    if activities:
        lines.append("## Recent Activities (Last 5)")
        for activity in activities[:5]:
            name = activity.get('name', 'Unnamed')
            date = activity.get('date', 'N/A')
            activity_type = activity.get('type', 'Unknown')
            distance = activity.get('distance_km', 0)
            duration = activity.get('duration_minutes', 0)
            
            line = f"- **{name}** ({activity_type}) - {date}"
            line += f"\n  - {distance:.2f} km, {duration:.1f} min"
            
            if activity.get('average_pace_min_per_km'):
                line += f", {activity['average_pace_min_per_km']} /km pace"
            if activity.get('calories'):
                line += f", {activity['calories']} cal"
            if activity.get('average_heartrate'):
                line += f", {activity['average_heartrate']} bpm"
            if activity.get('suffer_score'):
                line += f", suffer score: {activity['suffer_score']}"
            
            lines.append(line)
        lines.append("")
    
    return "\n".join(lines)


async def main():
    """Main entry point for the MCP server."""
    # Run the server using stdin/stdout streams
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="trmnl-running-dashboard",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )


if __name__ == "__main__":
    asyncio.run(main())
