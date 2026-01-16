# SigninLogs Exporter

Export SigninLogs from Azure Log Analytics hour by hour using service principal authentication. Data is exported in JSON format only.

## Prerequisites

1. **Azure Service Principal** with permissions to read Log Analytics workspace
2. **Log Analytics Workspace** with SigninLogs data
3. **Python 3.8+**

## Setup

### 1. Create Service Principal

```bash
# Create service principal
az ad sp create-for-rbac --name "LogAnalyticsExporter" --role "Log Analytics Reader" --scopes /subscriptions/{subscription-id}/resourceGroups/{resource-group}/providers/Microsoft.OperationalInsights/workspaces/{workspace-name}
```

Note the output:
- `appId` → AZURE_CLIENT_ID
- `password` → AZURE_CLIENT_SECRET
- `tenant` → AZURE_TENANT_ID

### 2. Get Log Analytics Workspace ID

```bash
# Get workspace ID
az monitor log-analytics workspace show --resource-group {resource-group} --workspace-name {workspace-name} --query customerId -o tsv
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root with your credentials:

```bash
AZURE_TENANT_ID=your-tenant-id
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-client-secret
LOG_ANALYTICS_WORKSPACE_ID=your-workspace-id
DAYS_TO_EXPORT=365  # Optional, defaults to 365
```

**Note**: The `.env` file is ignored by git to protect your credentials.

## Usage

### Run the script:

```bash
python export_signin_logs.py
```

### Output:

The script exports data hour by hour into separate JSON files:
- Individual files: `signin_logs_YYYYMMDD_HHMM.json` (one per hour)
- Saved to: `signin_logs_export/` directory

### Progress Display:

The script shows progress with compact indicators:
- `✓N` - Successfully exported N records
- `✓0` - No records for that hour
- `⚠N` - Partial results with N records
- `✗` - Failed to query
- `✗E` - Error during query

Example output:
```
[2025-01-15]
00:00 ✓125 01:00 ✓87 02:00 ✓0 03:00 ✓45 ...
```

## Permissions Required

The service principal needs:
- **Log Analytics Reader** role on the workspace, OR
- **Reader** role with custom permissions: `Microsoft.OperationalInsights/workspaces/query/read`

## Data Retrieved

The script exports the following fields from SigninLogs:
### Adjust Time Range

Set `DAYS_TO_EXPORT` in your `.env` file:
```bash
DAYS_TO_EXPORT=30  # Export last 30 days instead of 365
```

### Modify Query

Edit the `query` variable in `export_signin_logs.py` to:
- Add/remove fields
- Apply filters (e.g., specific users, apps, or IP ranges)
- Add aggregations

Example filter:
```kql
SigninLogs
| where UserPrincipalName contains "user@domain.com"
| project TimeGenerated, UserPrincipalName, AppDisplayName, Status
```

## Performance Notes

- The script processes **one hour at a time** to avoid timeouts with large datasets
- For 365 days: ~8,760 API calls (one per hour)
- Each hourly file is saved independently
- Failed hours are tracked and reported in the summary

## Troubleshooting

### Authentication Error
- Verify service principal credentials in `.env`
- DeviceDetail
- RiskDetail
- Review Azure AD sign-in logs are being sent to the workspace

### Query Timeout or Errors
- Time range is already split by hour to minimize timeouts
- Check network connectivity to Azure
- Verify Log Analytics workspace is accessible

### "Datetime with no tzinfo" Warning
- This has been fixed in the latest version
- Update your script if you see this warning

Edit the `query` variable in `export_signin_logs.py` to:
- Add/remove fields
- Apply filters (e.g., specific users, apps, or IP ranges)
- Change time range
- Add aggregations

## Troubleshooting

### Authentication Error
- Verify service principal credentials
- Check the service principal has appropriate permissions

### No Data Returned
- Verify the workspace ID is correct
- Check that SigninLogs table exists in your workspace
- Confirm there's data for the specified time range

### Query Timeout
- Reduce time range
- Add filters to the query
- Consider breaking into smaller time chunks
