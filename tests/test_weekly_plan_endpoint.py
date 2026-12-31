"""
Tests for posting a new weekly plan and for the dashboard reading it back.
Blob storage is replaced by an in-memory container; everything else is real code.
"""
import json

import azure.functions as func
import pytest
from azure.core.exceptions import ResourceExistsError, ResourceNotFoundError

import function_app
import plan_store

DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def make_plan(prefix='Easy'):
    return [{'day': day, 'workout': f'{prefix} {i}'} for i, day in enumerate(DAYS, 1)]


class FakeContainer:
    """In-memory stand-in for the two ContainerClient calls the app makes."""

    def __init__(self):
        self.exists = False
        self.blobs = {}
        self.broken = False

    def create_container(self):
        if self.broken:
            raise ConnectionError('storage down: secret-account-detail')
        if self.exists:
            raise ResourceExistsError('exists')
        self.exists = True

    def upload_blob(self, name, data, overwrite=False):
        if not self.exists:
            raise ResourceNotFoundError('no container')
        if name in self.blobs and not overwrite:
            raise ResourceExistsError('exists')
        self.blobs[name] = data.encode() if isinstance(data, str) else data

    def download_blob(self, name):
        if self.broken:
            raise ConnectionError('storage down')
        if name not in self.blobs:
            raise ResourceNotFoundError('no blob')
        content = self.blobs[name]

        class Downloader:
            def readall(self):
                return content

        return Downloader()


@pytest.fixture
def container(monkeypatch):
    fake = FakeContainer()
    monkeypatch.setattr(plan_store, '_get_container', lambda: fake)
    return fake


@pytest.fixture
def offline(monkeypatch):
    """Keep running-data away from Strava and the weather API."""
    def unavailable():
        raise RuntimeError('offline in tests')
    monkeypatch.setattr(function_app, 'StravaClient', unavailable)
    monkeypatch.setattr(function_app, 'WeatherClient', unavailable)
    monkeypatch.setenv('NEXT_EVENT_DATE', '2099-01-01')
    monkeypatch.setenv('WEEKLY_PLAN', json.dumps(make_plan('Setting')))


def call(name, method, body=b''):
    if not isinstance(body, bytes):
        body = json.dumps(body).encode()
    handler = getattr(function_app, name).build().get_user_function()
    return handler(func.HttpRequest(method=method, url=f'/api/{name}', body=body))


def post(body):
    return call('update_weekly_plan', 'POST', body)


def dashboard_workouts():
    response = call('get_running_data', 'GET')
    assert response.status_code == 200
    return [d['workout'] for d in json.loads(response.get_body())['weekly_plan']]


def workouts(plan):
    return [d['workout'] for d in plan]


def test_posted_plan_appears_on_dashboard(container, offline):
    response = post(make_plan('Posted'))
    assert response.status_code == 200
    assert json.loads(response.get_body())['weekly_plan'] == make_plan('Posted')
    assert dashboard_workouts() == workouts(make_plan('Posted'))


def test_second_post_replaces_first(container, offline):
    post(make_plan('First'))
    assert post(make_plan('Second')).status_code == 200
    assert dashboard_workouts() == workouts(make_plan('Second'))


def test_dashboard_uses_setting_when_nothing_posted(container, offline):
    assert dashboard_workouts() == workouts(make_plan('Setting'))


def test_dashboard_uses_setting_when_storage_fails(container, offline):
    container.broken = True
    assert dashboard_workouts() == workouts(make_plan('Setting'))


def test_dashboard_uses_setting_when_stored_plan_is_corrupt(container, offline):
    container.blobs[plan_store.BLOB_NAME] = b'not json'
    assert dashboard_workouts() == workouts(make_plan('Setting'))


def test_workout_text_is_trimmed(container):
    plan = make_plan()
    plan[0]['workout'] = '  Rest Day \n'
    body = json.loads(post(plan).get_body())
    assert body['weekly_plan'][0]['workout'] == 'Rest Day'


def _with(index, **changes):
    plan = make_plan()
    plan[index].update(changes)
    return plan


@pytest.mark.parametrize('body, expected', [
    (b'not json', 'JSON'),
    (b'\xff\xfe', 'JSON'),
    (b'', 'JSON'),
    ({'weekly_plan': make_plan()}, 'array'),
    (make_plan()[:6], 'seven'),
    (make_plan()[::-1], 'Monday'),
    (_with(1, day='Tues'), 'Tuesday'),
    (_with(2, workout='   '), 'Wednesday'),
    (_with(2, workout=5), 'Wednesday'),
    (['Rest'] * 7, 'Monday'),
])
def test_invalid_plan_is_rejected_and_current_plan_kept(container, offline, body, expected):
    post(make_plan('Current'))
    response = post(body)
    assert response.status_code == 400
    assert expected in json.loads(response.get_body())['error']
    assert dashboard_workouts() == workouts(make_plan('Current'))


def test_storage_failure_is_reported_without_details(container):
    container.broken = True
    response = post(make_plan())
    assert response.status_code == 500
    assert b'secret-account-detail' not in response.get_body()


def test_endpoint_is_post_only_and_needs_a_function_key():
    trigger = function_app.update_weekly_plan.build().get_trigger()
    assert trigger.route == 'weekly-plan'
    assert [str(getattr(m, 'value', m)) for m in trigger.methods] == ['POST']
    assert trigger.auth_level == func.AuthLevel.FUNCTION
