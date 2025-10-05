# Power BI Dashboard for Shipment Tracking

## Overview
This guide provides instructions for creating a comprehensive Power BI dashboard for real-time shipment tracking using the SQL Server database created by our Python pipeline.

## Prerequisites
- Power BI Desktop installed
- SQL Server database with shipment data
- ODBC driver for SQL Server

## Dashboard Components

### 1. Data Connection Setup

#### Step 1: Connect to SQL Server
1. Open Power BI Desktop
2. Click "Get Data" → "SQL Server"
3. Enter server details:
   - Server: `localhost` (or your SQL Server instance)
   - Database: `ShipmentTracking`
   - Data Connectivity mode: `DirectQuery` (for real-time updates)

#### Step 2: Select Tables
Select the following tables and views:
- `ShipmentDashboard` (main view)
- `CarrierPerformance` (performance metrics)
- `ShipmentEvents` (event history)
- `Customers` (customer information)

### 2. Dashboard Layout

#### Page 1: Executive Summary
**KPI Cards:**
- Total Active Shipments
- On-Time Delivery Rate (%)
- Average Delivery Time (days)
- Exception Rate (%)

**Visualizations:**
- **Shipment Status Distribution** (Donut Chart)
  - Data: Status field
  - Legend: Status values
  
- **Carrier Performance Comparison** (Clustered Column Chart)
  - X-axis: Carrier
  - Y-axis: SLA Percentage, Total Shipments
  
- **Daily Shipment Volume** (Line Chart)
  - X-axis: Created Date
  - Y-axis: Count of Tracking Numbers

#### Page 2: Real-Time Tracking
**Filters:**
- Date Range (Last 7 days, 30 days, Custom)
- Carrier (Multi-select)
- SLA Status (Multi-select)
- Customer (Multi-select)

**Visualizations:**
- **Live Shipment Status Map** (Map Visual)
  - Location: Current Location
  - Size: Weight
  - Color: SLA Status
  
- **Shipment Timeline** (Gantt Chart)
  - Task: Tracking Number
  - Start: Created Date
  - End: Delivery Date
  - Resource: Carrier

- **Exception Analysis** (Table)
  - Columns: Tracking Number, Carrier, Status, Location, Days Delayed

#### Page 3: Carrier Performance
**Metrics:**
- **SLA Compliance by Carrier** (100% Stacked Bar Chart)
  - Y-axis: Carrier
  - Values: SLA Met, SLA Missed, At Risk
  
- **Average Delivery Time** (Bar Chart)
  - X-axis: Carrier
  - Y-axis: Average Days in Transit
  
- **Service Type Performance** (Matrix)
  - Rows: Carrier, Service Type
  - Columns: SLA Status
  - Values: Count of Shipments

#### Page 4: Customer Analytics
**Visualizations:**
- **Top Customers by Volume** (Horizontal Bar Chart)
  - Y-axis: Customer Name
  - X-axis: Count of Shipments
  
- **Customer Satisfaction Metrics** (Cards)
  - On-Time Delivery Rate
  - Average Delivery Time
  - Exception Rate

### 3. Advanced Features

#### Real-Time Refresh
1. Go to "Modeling" → "Manage Relationships"
2. Set refresh interval to 15 minutes
3. Enable "DirectQuery" mode for real-time data

#### Custom Measures (DAX)
```dax
// SLA Compliance Rate
SLA Compliance Rate = 
DIVIDE(
    COUNTROWS(FILTER(ShipmentDashboard, ShipmentDashboard[sla_compliance] = "SLA Met")),
    COUNTROWS(ShipmentDashboard)
) * 100

// Average Delivery Time
Avg Delivery Time = 
AVERAGE(ShipmentDashboard[days_in_transit])

// Exception Rate
Exception Rate = 
DIVIDE(
    COUNTROWS(FILTER(ShipmentDashboard, ShipmentDashboard[sla_status] = "At Risk")),
    COUNTROWS(ShipmentDashboard)
) * 100

// Delivery Performance by Carrier
Carrier Performance = 
SUMMARIZE(
    ShipmentDashboard,
    ShipmentDashboard[carrier],
    "Total Shipments", COUNTROWS(ShipmentDashboard),
    "SLA Met", COUNTROWS(FILTER(ShipmentDashboard, ShipmentDashboard[sla_compliance] = "SLA Met")),
    "Avg Days", AVERAGE(ShipmentDashboard[days_in_transit])
)
```

#### Conditional Formatting
1. **SLA Status Color Coding:**
   - SLA Met: Green
   - SLA Missed: Red
   - At Risk: Yellow
   - In Progress: Blue

2. **Delivery Time Indicators:**
   - On Time: Green
   - Delayed: Red
   - Early: Blue

### 4. Mobile Optimization
1. Go to "View" → "Mobile Layout"
2. Arrange visualizations for mobile viewing
3. Test on mobile devices

### 5. Publishing and Sharing
1. Click "Publish" → "Publish to Power BI"
2. Select workspace
3. Configure refresh schedule
4. Set up row-level security if needed

## Dashboard Features

### Interactive Elements
- **Drill-through:** Click on carrier to see detailed breakdown
- **Cross-filtering:** Select date range to filter all visuals
- **Tooltips:** Hover for detailed information
- **Bookmarks:** Save specific views for quick access

### Alerts and Notifications
1. Set up data-driven alerts for:
   - Exception rate > 10%
   - SLA compliance < 95%
   - Delivery delays > 2 days

### Export Options
- Export to PDF for reports
- Export to PowerPoint for presentations
- Export data to Excel for analysis

## Performance Optimization

### Data Model Optimization
1. Use appropriate data types
2. Create calculated columns for frequently used metrics
3. Optimize relationships between tables

### Visual Performance
1. Limit data points in line charts
2. Use aggregation functions for large datasets
3. Implement data reduction techniques

## Troubleshooting

### Common Issues
1. **Connection Errors:** Verify SQL Server connection string
2. **Slow Performance:** Check DirectQuery vs Import mode
3. **Missing Data:** Verify database permissions
4. **Refresh Issues:** Check gateway configuration

### Best Practices
1. Use consistent date formats
2. Implement proper error handling
3. Regular backup of dashboard files
4. Version control for dashboard changes

## Sample Dashboard Queries

### Get Active Shipments
```sql
SELECT * FROM ShipmentDashboard 
WHERE status NOT IN ('Delivered', 'Exception')
AND last_update > DATEADD(hour, -24, GETDATE())
```

### Carrier Performance Summary
```sql
SELECT 
    carrier,
    COUNT(*) as total_shipments,
    AVG(days_in_transit) as avg_delivery_days,
    SUM(CASE WHEN sla_compliance = 'SLA Met' THEN 1 ELSE 0 END) as sla_met
FROM ShipmentDashboard
GROUP BY carrier
```

### Exception Analysis
```sql
SELECT 
    tracking_number,
    carrier,
    status,
    location,
    DATEDIFF(day, created_date, GETDATE()) as days_in_transit
FROM ShipmentDashboard
WHERE sla_status = 'At Risk'
ORDER BY days_in_transit DESC
```

This dashboard provides comprehensive visibility into shipment operations, enabling data-driven decision making and improved customer satisfaction through real-time tracking and performance monitoring.
