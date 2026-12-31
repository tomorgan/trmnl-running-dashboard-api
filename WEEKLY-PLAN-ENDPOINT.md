# Weekly Plan Endpoint

`POST /api/weekly-plan` replaces the weekly training plan shown on the dashboard. No settings change or restart is needed.

## Request

The body is a JSON array of all seven days, Monday to Sunday, in order:

```json
[
  {"day": "Monday", "workout": "Rest Day"},
  {"day": "Tuesday", "workout": "Speed Session"},
  {"day": "Wednesday", "workout": "Easy 3 & Strength"},
  {"day": "Thursday", "workout": "Easy 3 & Strides"},
  {"day": "Friday", "workout": "Rest Day"},
  {"day": "Saturday", "workout": "20 mins Shake Out"},
  {"day": "Sunday", "workout": "Long Run 10"}
]
```

Send a function key in the `x-functions-key` header. With the plan saved as `plan.json`, in PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri "https://<your-app>.azurewebsites.net/api/weekly-plan" -Headers @{ "x-functions-key" = $env:TRMNL_FUNCTION_KEY } -ContentType "application/json; charset=utf-8" -InFile plan.json
```

## Responses

| Status | Meaning |
|---|---|
| 200 | Saved. The body contains the plan as stored. |
| 400 | Invalid plan. `error` says what is wrong, and the current plan is kept. |
| 401 | Missing or wrong function key. |
| 500 | The plan could not be saved to storage. |

## How it works

- The plan is saved as `weekly-plan.json` in the `running-dashboard` container of the storage account in `AzureWebJobsStorage`. The container is created on the first post.
- `/api/running-data` reads that file on each request. If there isn't one, or it can't be read, it uses the `WEEKLY_PLAN` setting.
- Once a plan has been posted, changing `WEEKLY_PLAN` has no visible effect. Delete the blob to go back to the setting.
- The plan covers one week and does not roll over.
