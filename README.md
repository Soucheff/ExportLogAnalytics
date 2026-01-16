# SigninLogs Exporter

Export SigninLogs from Azure Log Analytics for the last one year using service principal authentication.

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

Copy `.env.example` to `.env` and fill in your values:

```bash
AZURE_TENANT_ID=your-tenant-id
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-client-secret
LOG_ANALYTICS_WORKSPACE_ID=your-workspace-id
```

## Usage

### Run the script:

```bash
python export_signin_logs.py
```

### Output:

The script creates two files:
- `signin_logs_YYYYMMDD_YYYYMMDD.csv` - CSV format for easy viewing
- `signin_logs_YYYYMMDD_YYYYMMDD.json` - JSON format preserving complex fields

## Permissions Required

The service principal needs:
- **Log Analytics Reader** role on the workspace, OR
- **Reader** role with custom permissions: `Microsoft.OperationalInsights/workspaces/query/read`

## Data Retrieved

The script exports the following fields from SigninLogs:
- TimeGenerated
- UserPrincipalName
- UserId
- AppDisplayName
- AppId
- IPAddress
- ClientAppUsed
- ConditionalAccessStatus
- Status
- Location
- DeviceDetail
- RiskDetail
- RiskLevelAggregated
- RiskLevelDuringSignIn
- RiskState

## Customization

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
