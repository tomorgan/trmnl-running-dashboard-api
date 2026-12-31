"""
Tests for the connector's update_weekly_plan tool.
Only the HTTP transport is replaced; requests are built by the real server code.
"""
import asyncio
import json

import httpx
import pytest

import mcp_server

WEEK = {
    'monday': 'Rest Day', 'tuesday': 'Speed Session', 'wednesday': 'Easy 3 & Strength',
    'thursday': 'Easy 3', 'friday': 'Rest Day', 'saturday': 'Shake Out', 'sunday': 'Long Run 10',
}
PLAN = [{'day': day.capitalize(), 'workout': workout} for day, workout in WEEK.items()]


@pytest.fixture
def api(monkeypatch):
    """Record requests and reply with api.reply."""
    class Api:
        requests = []
        reply = httpx.Response(200, json={'status': 'saved', 'weekly_plan': PLAN})

    api = Api()
    api.requests = []

    def handle(request):
        api.requests.append(request)
        return api.reply

    real_client = httpx.AsyncClient
    monkeypatch.setattr(mcp_server.httpx, 'AsyncClient',
                        lambda **kw: real_client(transport=httpx.MockTransport(handle), **kw))
    monkeypatch.setattr(mcp_server, 'AZURE_FUNCTION_BASE_URL', 'https://example.test')
    monkeypatch.setattr(mcp_server, 'AZURE_FUNCTION_KEY', 'test-key')
    return api


def call(arguments):
    return asyncio.run(mcp_server.handle_call_tool('update_weekly_plan', arguments))[0].text


def test_tool_requires_every_day():
    tools = {t.name: t for t in asyncio.run(mcp_server.handle_list_tools())}
    schema = tools['update_weekly_plan'].inputSchema
    assert schema['required'] == list(WEEK)
    assert list(schema['properties']) == list(WEEK)


def test_posts_seven_days_in_order_whatever_order_they_arrive_in(api):
    call(dict(reversed(WEEK.items())))
    request, = api.requests
    assert (request.method, request.url.path) == ('POST', '/api/weekly-plan')
    assert json.loads(request.content) == PLAN


def test_key_is_sent_in_header_not_url(api):
    call(WEEK)
    assert api.requests[0].headers['x-functions-key'] == 'test-key'
    assert 'test-key' not in str(api.requests[0].url)


def test_confirms_the_plan_the_api_saved(api):
    text = call(WEEK)
    assert 'saved' in text.lower()
    assert '**Sunday**: Long Run 10' in text


def test_reports_why_the_api_rejected_a_plan(api):
    api.reply = httpx.Response(400, json={'error': 'Monday must have a non-empty "workout" text'})
    text = call({**WEEK, 'monday': ' '})
    assert text.startswith('Error')
    assert 'Monday must have' in text


def test_missing_day_is_not_posted(api):
    text = call({k: v for k, v in WEEK.items() if k != 'friday'})
    assert 'friday' in text
    assert api.requests == []


@pytest.mark.parametrize('tool, arguments, path', [
    ('get_running_data', {}, '/api/running-data'),
    ('get_nutrition_data', {'days': 7}, '/api/nutrition-data'),
    ('update_weekly_plan', WEEK, '/api/weekly-plan'),
])
def test_key_is_sent_but_never_logged(api, caplog, tool, arguments, path):
    caplog.set_level('DEBUG')
    asyncio.run(mcp_server.handle_call_tool(tool, arguments))
    request, = api.requests
    assert request.url.path == path
    assert request.headers.get('x-functions-key') == 'test-key'
    assert path in caplog.text  # the request itself is logged
    assert 'test-key' not in caplog.text


def test_nutrition_days_are_still_sent(api):
    asyncio.run(mcp_server.handle_call_tool('get_nutrition_data', {'days': 7}))
    assert dict(api.requests[0].url.params) == {'days': '7'}
