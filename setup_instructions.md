# End-to-End Shipment Tracking Dashboard - Setup Instructions

## Overview
This project provides a complete solution for real-time shipment tracking using Python APIs, SQL Server database, and Power BI visualization.

## Prerequisites

### Software Requirements
- **Python 3.8+** with pip
- **SQL Server 2019+** or SQL Server Express
- **Power BI Desktop** (latest version)
- **ODBC Driver 17 for SQL Server**
- **Git** (for version control)

### API Access
You'll need API keys from shipping carriers:
- **FedEx Developer Account** (https://developer.fedex.com/)
- **UPS Developer Account** (https://developer.ups.com/)
- **DHL Developer Account** (https://developer.dhl.com/)

## Installation Steps

### 1. Clone or Download Project
```bash
git clone <repository-url>
cd "End-to-End Shipment Tracking Dashboard"
```

### 2. Python Environment Setup
```bash
# Create virtual environment
python -m venv shipment_tracking_env

# Activate virtual environment
# Windows:
shipment_tracking_env\Scripts\activate
# Linux/Mac:
source shipment_tracking_env/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. SQL Server Database Setup
```sql
-- Run the database setup script
-- Open SQL Server Management Studio and execute:
sqlcmd -S localhost -i database_setup.sql
```

Or manually:
1. Open SQL Server Management Studio
2. Connect to your SQL Server instance
3. Open and execute `database_setup.sql`
4. Verify database `ShipmentTracking` is created with all tables

### 4. Configuration Setup
1. Copy `config.ini` to your working directory
2. Update database connection details:
   ```ini
   [DATABASE]
   server=your_sql_server_name
   database=ShipmentTracking
   username=your_username
   password=your_password
   ```

3. Add your API keys:
   ```ini
   [FEDEX]
   api_key=your_actual_fedex_api_key
   
   [UPS]
   api_key=your_actual_ups_api_key
   
   [DHL]
   api_key=your_actual_dhl_api_key
   ```

### 5. Generate Sample Data (Optional)
```bash
python data_generator.py
```
This creates sample data for testing the dashboard.

### 6. Test Python Pipeline
```bash
python shipment_tracker.py
```
This will run the tracking system once. For continuous operation, see the deployment section.

## Power BI Dashboard Setup

### 1. Connect to Database
1. Open Power BI Desktop
2. Click "Get Data" → "SQL Server"
3. Enter connection details:
   - Server: `localhost` (or your SQL Server)
   - Database: `ShipmentTracking`
   - Data Connectivity mode: `DirectQuery`

### 2. Import Data
Select these tables/views:
- `ShipmentDashboard` (main dashboard view)
- `CarrierPerformance` (performance metrics)
- `ShipmentEvents` (event history)
- `Customers` (customer data)

### 3. Build Dashboard
Follow the detailed guide in `Power_BI_Dashboard_Guide.md` to create:
- Executive Summary page
- Real-Time Tracking page
- Carrier Performance page
- Customer Analytics page

## Deployment Options

### Option 1: Local Development
```bash
# Run tracking system manually
python shipment_tracker.py

# Or run as scheduled task (Windows)
schtasks /create /tn "ShipmentTracking" /tr "python C:\path\to\shipment_tracker.py" /sc minute /mo 15
```

### Option 2: Windows Service
Create a Windows service using `NSSM` (Non-Sucking Service Manager):
```bash
# Download NSSM from https://nssm.cc/
nssm install ShipmentTracking python.exe
nssm set ShipmentTracking Application C:\path\to\python.exe
nssm set ShipmentTracking AppParameters C:\path\to\shipment_tracker.py
nssm set ShipmentTracking AppDirectory C:\path\to\project
nssm start ShipmentTracking
```

### Option 3: Docker Container
```dockerfile
# Create Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "shipment_tracker.py"]
```

```bash
# Build and run
docker build -t shipment-tracker .
docker run -d --name shipment-tracker shipment-tracker
```

### Option 4: Cloud Deployment (Azure)
1. Create Azure SQL Database
2. Deploy Python app to Azure App Service
3. Set up Azure Logic Apps for scheduling
4. Use Azure Power BI Service for dashboard hosting

## Configuration Options

### Tracking Frequency
Modify `config.ini`:
```ini
[TRACKING]
update_interval_minutes=15  # Update every 15 minutes
max_retry_attempts=3        # Retry failed API calls 3 times
timeout_seconds=30          # API timeout
```

### Database Settings
```ini
[DATABASE]
# Connection pooling
max_connections=10
connection_timeout=30

# Backup settings
backup_interval_hours=24
retention_days=30
```

### API Rate Limiting
```ini
[API_SETTINGS]
# Respect carrier rate limits
fedex_rate_limit=100  # requests per minute
ups_rate_limit=200
dhl_rate_limit=150
```

## Monitoring and Maintenance

### Log Files
- `shipment_tracking.log` - Main application log
- Check for errors, warnings, and performance metrics

### Database Maintenance
```sql
-- Regular cleanup of old events
DELETE FROM ShipmentEvents 
WHERE event_date < DATEADD(day, -90, GETDATE())

-- Index maintenance
ALTER INDEX ALL ON Shipments REBUILD
```

### Performance Monitoring
- Monitor API response times
- Track database query performance
- Watch for failed tracking numbers

## Troubleshooting

### Common Issues

#### 1. Database Connection Failed
- Verify SQL Server is running
- Check connection string in `config.ini`
- Ensure ODBC driver is installed
- Test connection with SQL Server Management Studio

#### 2. API Authentication Errors
- Verify API keys are correct and active
- Check API endpoint URLs
- Ensure proper authentication headers
- Review carrier-specific API documentation

#### 3. No Data in Dashboard
- Verify Python pipeline is running
- Check database for recent data
- Ensure Power BI is using DirectQuery mode
- Verify table relationships in Power BI

#### 4. Slow Performance
- Optimize database indexes
- Reduce tracking frequency if needed
- Use Import mode instead of DirectQuery for large datasets
- Implement data archiving

### Debug Mode
Enable debug logging:
```python
# In shipment_tracker.py
logging.basicConfig(level=logging.DEBUG)
```

### Test API Connections
```python
# Test individual carrier APIs
python -c "
from shipment_tracker import ShipmentTracker
tracker = ShipmentTracker()
result = tracker.fetch_shipment_data('1Z999AA1234567890', 'ups')
print(result)
"
```

## Security Considerations

### API Key Security
- Store API keys in environment variables or secure key vault
- Never commit API keys to version control
- Rotate API keys regularly
- Use least-privilege access

### Database Security
- Use Windows Authentication when possible
- Encrypt database connections
- Implement row-level security in Power BI
- Regular security updates

### Network Security
- Use HTTPS for all API calls
- Implement firewall rules
- Monitor for suspicious activity
- Use VPN for remote access

## Backup and Recovery

### Database Backup
```sql
-- Full backup
BACKUP DATABASE ShipmentTracking 
TO DISK = 'C:\Backups\ShipmentTracking_Full.bak'

-- Transaction log backup
BACKUP LOG ShipmentTracking 
TO DISK = 'C:\Backups\ShipmentTracking_Log.trn'
```

### Configuration Backup
- Backup `config.ini` file
- Export Power BI dashboard files (.pbix)
- Document custom DAX measures
- Version control all code changes

## Support and Updates

### Getting Help
1. Check log files for error messages
2. Review carrier API documentation
3. Consult SQL Server and Power BI documentation
4. Check project issues/forums

### Updates
- Regularly update Python packages
- Keep SQL Server updated
- Update Power BI Desktop
- Monitor carrier API changes

### Performance Tuning
- Monitor query execution plans
- Optimize DAX measures
- Implement data archiving strategies
- Scale infrastructure as needed

This setup provides a robust foundation for real-time shipment tracking with comprehensive monitoring and visualization capabilities.
