"""
Export SigninLogs from Azure Log Analytics for the last one year.
Uses service principal (client credentials) for authentication.
"""

import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from azure.identity import ClientSecretCredential
from azure.monitor.query import LogsQueryClient, LogsQueryStatus
import pandas as pd
import json

def export_signin_logs():
    """
    Export SigninLogs from Log Analytics workspace to JSON files, hour by hour.
    """
    
    # Load environment variables from .env file
    load_dotenv()
    
    # Configuration from environment variables
    tenant_id = os.getenv("AZURE_TENANT_ID")
    client_id = os.getenv("AZURE_CLIENT_ID")
    client_secret = os.getenv("AZURE_CLIENT_SECRET")
    workspace_id = os.getenv("LOG_ANALYTICS_WORKSPACE_ID")
    days_to_export = int(os.getenv("DAYS_TO_EXPORT", "365"))
    
    if not all([tenant_id, client_id, client_secret, workspace_id, days_to_export]):
        raise ValueError(
            "Missing required environment variables:\n"
            "- AZURE_TENANT_ID\n"
            "- AZURE_CLIENT_ID\n"
            "- AZURE_CLIENT_SECRET\n"
            "- LOG_ANALYTICS_WORKSPACE_ID"
            "- DAYS_TO_EXPORT (optional, defaults to 365)"
        )
    
    # Create credential using service principal
    credential = ClientSecretCredential(
        tenant_id=tenant_id,
        client_id=client_id,
        client_secret=client_secret,
        scopes=["https://api.loganalytics.io/.default"]
    )
    
    # Create Log Analytics query client
    logs_client = LogsQueryClient(credential)
    
    # Calculate time range (last one year) with UTC timezone
    end_time = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    start_time = end_time - timedelta(days=days_to_export)
    
    # KQL query to retrieve SigninLogs
    query = """
    SigninLogs
    | project 
        TimeGenerated,
        UserPrincipalName,
        UserId,
        AppDisplayName,
        AppId,
        IPAddress,
        ClientAppUsed,
        ConditionalAccessStatus,
        Status,
        Location,
        DeviceDetail,
        RiskDetail,
        RiskLevelAggregated,
        RiskLevelDuringSignIn,
        RiskState
    | order by TimeGenerated desc
    """
    
    print(f"Querying SigninLogs from {start_time} to {end_time}...")
    total_hours = int((end_time - start_time).total_seconds() / 3600)
    print(f"Total hours to process: {total_hours:,}")
    print("-" * 80)
    
    # Create output directory
    output_dir = "signin_logs_export"
    os.makedirs(output_dir, exist_ok=True)
    
    # Statistics tracking
    total_records = 0
    successful_hours = 0
    failed_hours = 0
    
    try:
        current_time = start_time
        hour_count = 0
        
        while current_time < end_time:
            hour_end = current_time + timedelta(hours=1)
            
            # Progress indicator every 24 hours
            if hour_count % 24 == 0:
                print(f"\n[{current_time.strftime('%Y-%m-%d')}]")
            
            print(f"{current_time.strftime('%H:00')}", end=" ")
            
            try:
                # Execute query for this hour
                response = logs_client.query_workspace(
                    workspace_id=workspace_id,
                    query=query,
                    timespan=(current_time, hour_end)
                )
                
                if response.status == LogsQueryStatus.SUCCESS:
                    data = response.tables[0]
                    
                    if data.rows:
                        # Convert to pandas DataFrame
                        columns = [col if isinstance(col, str) else col.name for col in data.columns]
                        df = pd.DataFrame(data.rows, columns=columns)
                        
                        record_count = len(df)
                        total_records += record_count
                        
                        # Save hourly file as JSON
                        hourly_json = f"{output_dir}/signin_logs_{current_time.strftime('%Y%m%d_%H%M')}.json"
                        df.to_json(hourly_json, orient='records', indent=2)
                        
                        print(f"✓{record_count}", end=" ")
                        successful_hours += 1
                    else:
                        print("✓0", end=" ")
                        successful_hours += 1
                        
                elif response.status == LogsQueryStatus.PARTIAL:
                    if response.partial_data:
                        data = response.partial_data[0]
                        columns = [col if isinstance(col, str) else col.name for col in data.columns]
                        df = pd.DataFrame(data.rows, columns=columns)
                        
                        if not df.empty:
                            record_count = len(df)
                            total_records += record_count
                            
                            hourly_json = f"{output_dir}/signin_logs_{current_time.strftime('%Y%m%d_%H%M')}_partial.json"
                            df.to_json(hourly_json, orient='records', indent=2)
                            print(f"⚠{record_count}", end=" ")
                        else:
                            print("⚠0", end=" ")
                    else:
                        print("⚠", end=" ")
                    successful_hours += 1
                else:
                    print("✗", end=" ")
                    failed_hours += 1
                    
            except Exception as e:
                print("✗E", end=" ")
                failed_hours += 1
            
            # Move to next hour
            current_time = hour_end
            hour_count += 1
        
        # Print summary statistics
        print("\n" + "=" * 80)
        print("SUMMARY:")
        print(f"  Total records: {total_records:,}")
        print(f"  Successful hours: {successful_hours:,}")
        print(f"  Failed hours: {failed_hours:,}")
        print(f"\nAll files saved to: {output_dir}/")
    except Exception as e:
        print(f"\nFatal error: {e}")
        raise
    finally:
        credential.close()
        print("\nExport completed.")

if __name__ == "__main__":
    export_signin_logs()
