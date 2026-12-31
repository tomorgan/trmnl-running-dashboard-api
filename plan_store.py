"""
Storage for the weekly training plan.

The plan posted to /api/weekly-plan is kept as a blob in the storage account the
function app already uses, so it can change without editing settings or restarting.
"""
import json
import os

from azure.core.exceptions import ResourceExistsError, ResourceNotFoundError
from azure.storage.blob import ContainerClient, LinearRetry

CONTAINER_NAME = 'running-dashboard'
BLOB_NAME = 'weekly-plan.json'
DAY_NAMES = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def _get_container():
    # Short timeouts and few retries: the dashboard should fall back to the
    # WEEKLY_PLAN setting quickly rather than hang if storage is unavailable.
    return ContainerClient.from_connection_string(
        os.environ['AzureWebJobsStorage'],
        CONTAINER_NAME,
        connection_timeout=5,
        read_timeout=5,
        retry_policy=LinearRetry(backoff=1, retry_total=1, random_jitter_range=0)
    )


def validate_weekly_plan(plan):
    """
    Check a weekly plan and return a clean copy.

    Args:
        plan: Parsed JSON; must be seven {"day", "workout"} objects, Monday to Sunday

    Returns:
        list: The plan with only the expected fields and trimmed workout text

    Raises:
        ValueError: If the plan is not valid, with a message suitable for the caller
    """
    if not isinstance(plan, list):
        raise ValueError('The plan must be a JSON array of days')
    if len(plan) != len(DAY_NAMES):
        raise ValueError(f'The plan must have seven days, Monday to Sunday; got {len(plan)}')

    cleaned = []
    for position, (expected_day, entry) in enumerate(zip(DAY_NAMES, plan), 1):
        if not isinstance(entry, dict) or entry.get('day') != expected_day:
            raise ValueError(f'Entry {position} must have "day": "{expected_day}"')
        workout = entry.get('workout')
        if not isinstance(workout, str) or not workout.strip():
            raise ValueError(f'{expected_day} must have a non-empty "workout" text')
        cleaned.append({'day': expected_day, 'workout': workout.strip()})
    return cleaned


def save_weekly_plan(plan):
    """Save a validated plan, replacing any earlier one."""
    container = _get_container()
    try:
        container.create_container()
    except ResourceExistsError:
        pass
    container.upload_blob(BLOB_NAME, json.dumps(plan), overwrite=True)


def load_weekly_plan():
    """
    Load the saved plan.

    Returns:
        list: The plan, or None if none has been saved
    """
    try:
        content = _get_container().download_blob(BLOB_NAME).readall()
    except ResourceNotFoundError:
        return None
    return validate_weekly_plan(json.loads(content))
