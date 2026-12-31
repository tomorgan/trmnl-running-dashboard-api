"""
Test script for MCP server.
Tests the server startup and tool definitions without requiring Claude Desktop.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all required modules can be imported."""
    try:
        import httpx
        print("✓ httpx imported")
    except ImportError:
        print("✗ httpx not installed. Run: pip install httpx")
        return False
    
    try:
        import mcp
        print("✓ mcp imported")
    except ImportError:
        print("✗ mcp not installed. Run: pip install mcp")
        return False
    
    return True


def test_server_definition():
    """Test that the MCP server is properly defined."""
    try:
        import mcp_server
        print("✓ mcp_server module loaded")
        
        # Check server instance exists
        assert hasattr(mcp_server, 'server'), "Server instance not found"
        print("✓ Server instance exists")
        
        # Check handler functions exist
        assert hasattr(mcp_server, 'handle_list_tools'), "handle_list_tools not found"
        print("✓ handle_list_tools defined")
        
        assert hasattr(mcp_server, 'handle_call_tool'), "handle_call_tool not found"
        print("✓ handle_call_tool defined")
        
        # Check formatting functions exist
        assert hasattr(mcp_server, 'format_running_data'), "format_running_data not found"
        print("✓ format_running_data defined")
        
        assert hasattr(mcp_server, 'format_nutrition_data'), "format_nutrition_data not found"
        print("✓ format_nutrition_data defined")
        
        return True
    except Exception as e:
        print(f"✗ Error loading server: {e}")
        return False


def test_environment():
    """Test environment configuration."""
    base_url = os.getenv('AZURE_FUNCTION_BASE_URL')
    function_key = os.getenv('AZURE_FUNCTION_KEY')
    
    if base_url:
        print(f"✓ AZURE_FUNCTION_BASE_URL set: {base_url}")
    else:
        print("⚠ AZURE_FUNCTION_BASE_URL not set (required for actual API calls)")
    
    if function_key:
        print(f"✓ AZURE_FUNCTION_KEY set: {function_key[:10]}...")
    else:
        print("⚠ AZURE_FUNCTION_KEY not set (required for actual API calls)")
    
    return True


async def test_tool_listing():
    """Test that tools are properly defined."""
    try:
        import mcp_server
        
        # Get the decorated function
        tools = await mcp_server.handle_list_tools()
        
        print(f"✓ Tools list returned: {len(tools)} tools")
        
        tool_names = [tool.name for tool in tools]
        print(f"✓ Tool names: {', '.join(tool_names)}")
        
        # Verify expected tools
        assert 'get_running_data' in tool_names, "get_running_data tool not found"
        print("✓ get_running_data tool defined")
        
        assert 'get_nutrition_data' in tool_names, "get_nutrition_data tool not found"
        print("✓ get_nutrition_data tool defined")
        
        # Check tool schemas
        for tool in tools:
            assert hasattr(tool, 'inputSchema'), f"{tool.name} missing inputSchema"
            print(f"✓ {tool.name} has valid schema")
        
        return True
    except Exception as e:
        print(f"✗ Error testing tools: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_formatting_functions():
    """Test data formatting functions."""
    try:
        import mcp_server
        
        # Test running data formatter
        test_running_data = {
            'weekly_miles': 15.5,
            'target_miles': 25.0,
            'weeks_until_event': 8,
            'event_name': 'Test Marathon',
            'progress_percentage': 62,
            'quote': 'Test quote',
            'has_weekly_plan': True,
            'weekly_plan': [
                {
                    'day': 'Monday',
                    'day_short': 'Mon',
                    'workout': 'Rest',
                    'completed': False
                },
                {
                    'day': 'Tuesday',
                    'day_short': 'Tue',
                    'workout': 'Easy 5 miles',
                    'completed': True,
                    'distance_miles': 5.2,
                    'pace_per_mile': '8:30'
                }
            ]
        }
        
        formatted = mcp_server.format_running_data(test_running_data)
        assert '15.5 / 25.0 miles' in formatted
        assert 'Test Marathon' in formatted
        print("✓ format_running_data works correctly")
        
        # Test nutrition data formatter
        test_nutrition_data = {
            'period': {'days': 30, 'start_date': '2026-01-01', 'end_date': '2026-01-30'},
            'summary': {
                'total_activities': 20,
                'total_distance_km': 100,
                'total_distance_miles': 62,
                'total_calories': 5000
            },
            'weekly_averages': {
                'activities_per_week': 5,
                'distance_km_per_week': 25
            },
            'daily_averages': {
                'activities_per_day': 0.7,
                'calories_per_day': 170
            },
            'activity_types': {},
            'activities': []
        }
        
        formatted = mcp_server.format_nutrition_data(test_nutrition_data)
        assert '100 km' in formatted
        assert '5,000' in formatted or '5000' in formatted
        print("✓ format_nutrition_data works correctly")
        
        return True
    except Exception as e:
        print(f"✗ Error testing formatting: {e}")
        import traceback
        traceback.print_exc()
        return False


async def run_tests():
    """Run all tests."""
    print("=" * 60)
    print("MCP Server Test Suite")
    print("=" * 60)
    print()
    
    print("1. Testing imports...")
    if not test_imports():
        print("\n❌ Import tests failed")
        return False
    print()
    
    print("2. Testing server definition...")
    if not test_server_definition():
        print("\n❌ Server definition tests failed")
        return False
    print()
    
    print("3. Testing environment...")
    test_environment()
    print()
    
    print("4. Testing tool listing...")
    if not await test_tool_listing():
        print("\n❌ Tool listing tests failed")
        return False
    print()
    
    print("5. Testing formatting functions...")
    if not test_formatting_functions():
        print("\n❌ Formatting tests failed")
        return False
    print()
    
    print("=" * 60)
    print("✅ All tests passed!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Set environment variables:")
    print("   - AZURE_FUNCTION_BASE_URL")
    print("   - AZURE_FUNCTION_KEY")
    print("2. Configure Claude Desktop (see MCP-QUICKSTART.md)")
    print("3. Restart Claude Desktop")
    print("4. Test with: 'Can you get my running data?'")
    print()
    return True


if __name__ == '__main__':
    import asyncio
    
    try:
        result = asyncio.run(run_tests())
        sys.exit(0 if result else 1)
    except Exception as e:
        print(f"\n❌ Test suite failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
