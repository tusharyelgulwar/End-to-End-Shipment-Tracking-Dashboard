-- End-to-End Shipment Tracking Dashboard - Database Schema
-- SQL Server Database Setup Script

-- Create database if it doesn't exist
IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'ShipmentTracking')
BEGIN
    CREATE DATABASE ShipmentTracking;
END
GO

USE ShipmentTracking;
GO

-- Create Shipments table
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[Shipments]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[Shipments] (
        [id] [int] IDENTITY(1,1) NOT NULL,
        [tracking_number] [nvarchar](50) NOT NULL,
        [carrier] [nvarchar](20) NOT NULL,
        [created_date] [datetime2](7) NOT NULL,
        [last_update] [datetime2](7) NOT NULL,
        [status] [nvarchar](100) NULL,
        [location] [nvarchar](200) NULL,
        [delivery_date] [datetime2](7) NULL,
        [sla_status] [nvarchar](50) NULL,
        [customer_name] [nvarchar](100) NULL,
        [origin] [nvarchar](200) NULL,
        [destination] [nvarchar](200) NULL,
        [service_type] [nvarchar](50) NULL,
        [weight] [decimal](10,2) NULL,
        [dimensions] [nvarchar](100) NULL,
        CONSTRAINT [PK_Shipments] PRIMARY KEY CLUSTERED ([id] ASC)
    );
END
GO

-- Create ShipmentEvents table for tracking history
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[ShipmentEvents]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[ShipmentEvents] (
        [id] [int] IDENTITY(1,1) NOT NULL,
        [tracking_number] [nvarchar](50) NOT NULL,
        [event_date] [datetime2](7) NOT NULL,
        [event_status] [nvarchar](100) NOT NULL,
        [location] [nvarchar](200) NULL,
        [description] [nvarchar](500) NULL,
        [carrier] [nvarchar](20) NOT NULL,
        CONSTRAINT [PK_ShipmentEvents] PRIMARY KEY CLUSTERED ([id] ASC)
    );
END
GO

-- Create Customers table
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[Customers]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[Customers] (
        [id] [int] IDENTITY(1,1) NOT NULL,
        [customer_name] [nvarchar](100) NOT NULL,
        [email] [nvarchar](100) NULL,
        [phone] [nvarchar](20) NULL,
        [address] [nvarchar](500) NULL,
        [created_date] [datetime2](7) NOT NULL,
        CONSTRAINT [PK_Customers] PRIMARY KEY CLUSTERED ([id] ASC)
    );
END
GO

-- Create SLA_Targets table for performance tracking
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[SLA_Targets]') AND type in (N'U'))
BEGIN
    CREATE TABLE [dbo].[SLA_Targets] (
        [id] [int] IDENTITY(1,1) NOT NULL,
        [carrier] [nvarchar](20) NOT NULL,
        [service_type] [nvarchar](50) NOT NULL,
        [origin_country] [nvarchar](50) NOT NULL,
        [destination_country] [nvarchar](50) NOT NULL,
        [target_days] [int] NOT NULL,
        [created_date] [datetime2](7) NOT NULL,
        CONSTRAINT [PK_SLA_Targets] PRIMARY KEY CLUSTERED ([id] ASC)
    );
END
GO

-- Create indexes for better performance
CREATE NONCLUSTERED INDEX [IX_Shipments_TrackingNumber] ON [dbo].[Shipments] ([tracking_number]);
CREATE NONCLUSTERED INDEX [IX_Shipments_LastUpdate] ON [dbo].[Shipments] ([last_update]);
CREATE NONCLUSTERED INDEX [IX_Shipments_Carrier] ON [dbo].[Shipments] ([carrier]);
CREATE NONCLUSTERED INDEX [IX_Shipments_SLAStatus] ON [dbo].[Shipments] ([sla_status]);

CREATE NONCLUSTERED INDEX [IX_ShipmentEvents_TrackingNumber] ON [dbo].[ShipmentEvents] ([tracking_number]);
CREATE NONCLUSTERED INDEX [IX_ShipmentEvents_EventDate] ON [dbo].[ShipmentEvents] ([event_date]);

-- Insert sample SLA targets
INSERT INTO [dbo].[SLA_Targets] ([carrier], [service_type], [origin_country], [destination_country], [target_days], [created_date])
VALUES 
('fedex', 'Express', 'US', 'US', 1),
('fedex', 'Ground', 'US', 'US', 3),
('ups', 'Next Day Air', 'US', 'US', 1),
('ups', 'Ground', 'US', 'US', 3),
('dhl', 'Express', 'US', 'US', 2),
('dhl', 'Standard', 'US', 'US', 5);

-- Insert sample customers
INSERT INTO [dbo].[Customers] ([customer_name], [email], [phone], [address], [created_date])
VALUES 
('Acme Corporation', 'shipping@acme.com', '+1-555-0123', '123 Business Ave, New York, NY 10001', GETDATE()),
('TechStart Inc', 'logistics@techstart.com', '+1-555-0456', '456 Innovation St, San Francisco, CA 94105', GETDATE()),
('Global Trading Co', 'orders@globaltrading.com', '+1-555-0789', '789 Commerce Blvd, Chicago, IL 60601', GETDATE());

-- Insert sample shipments
INSERT INTO [dbo].[Shipments] ([tracking_number], [carrier], [created_date], [last_update], [status], [location], [delivery_date], [sla_status], [customer_name], [origin], [destination], [service_type], [weight], [dimensions])
VALUES 
('1Z999AA1234567890', 'ups', '2024-01-15 08:00:00', '2024-01-15 14:30:00', 'In Transit', 'Chicago, IL', '2024-01-16 17:00:00', 'On Track', 'Acme Corporation', 'New York, NY', 'Los Angeles, CA', 'Ground', 15.50, '12x8x6'),
('FX1234567890', 'fedex', '2024-01-15 09:30:00', '2024-01-15 16:45:00', 'Delivered', 'Los Angeles, CA', '2024-01-15 14:20:00', 'Delivered', 'TechStart Inc', 'San Francisco, CA', 'Seattle, WA', 'Express', 8.25, '10x6x4'),
('DHL1234567890', 'dhl', '2024-01-14 10:15:00', '2024-01-15 11:20:00', 'Exception', 'Denver, CO', '2024-01-17 12:00:00', 'At Risk', 'Global Trading Co', 'Chicago, IL', 'Miami, FL', 'Standard', 22.75, '15x12x8'),
('1Z999BB9876543210', 'ups', '2024-01-15 11:45:00', '2024-01-15 13:15:00', 'In Transit', 'Atlanta, GA', '2024-01-18 16:00:00', 'On Track', 'Acme Corporation', 'Boston, MA', 'Houston, TX', 'Ground', 12.00, '14x10x5');

-- Insert sample shipment events
INSERT INTO [dbo].[ShipmentEvents] ([tracking_number], [event_date], [event_status], [location], [description], [carrier])
VALUES 
('1Z999AA1234567890', '2024-01-15 08:00:00', 'Picked Up', 'New York, NY', 'Package picked up from sender', 'ups'),
('1Z999AA1234567890', '2024-01-15 12:30:00', 'In Transit', 'Philadelphia, PA', 'Package in transit to destination', 'ups'),
('1Z999AA1234567890', '2024-01-15 14:30:00', 'In Transit', 'Chicago, IL', 'Package arrived at distribution center', 'ups'),
('FX1234567890', '2024-01-15 09:30:00', 'Picked Up', 'San Francisco, CA', 'Package picked up from sender', 'fedex'),
('FX1234567890', '2024-01-15 11:45:00', 'In Transit', 'Oakland, CA', 'Package in transit', 'fedex'),
('FX1234567890', '2024-01-15 14:20:00', 'Delivered', 'Seattle, WA', 'Package delivered to recipient', 'fedex');

-- Create views for Power BI
CREATE VIEW [dbo].[ShipmentDashboard] AS
SELECT 
    s.tracking_number,
    s.carrier,
    s.status,
    s.location,
    s.delivery_date,
    s.sla_status,
    s.customer_name,
    s.origin,
    s.destination,
    s.service_type,
    s.weight,
    s.dimensions,
    s.created_date,
    s.last_update,
    CASE 
        WHEN s.status = 'Delivered' AND s.delivery_date <= DATEADD(day, 
            (SELECT target_days FROM SLA_Targets st 
             WHERE st.carrier = s.carrier 
             AND st.service_type = s.service_type 
             AND st.origin_country = 'US' 
             AND st.destination_country = 'US'), 
            s.created_date) THEN 'SLA Met'
        WHEN s.status = 'Delivered' AND s.delivery_date > DATEADD(day, 
            (SELECT target_days FROM SLA_Targets st 
             WHERE st.carrier = s.carrier 
             AND st.service_type = s.service_type 
             AND st.origin_country = 'US' 
             AND st.destination_country = 'US'), 
            s.created_date) THEN 'SLA Missed'
        WHEN s.status != 'Delivered' AND DATEDIFF(day, s.created_date, GETDATE()) > 
            (SELECT target_days FROM SLA_Targets st 
             WHERE st.carrier = s.carrier 
             AND st.service_type = s.service_type 
             AND st.origin_country = 'US' 
             AND st.destination_country = 'US') THEN 'SLA At Risk'
        ELSE 'In Progress'
    END as sla_compliance,
    DATEDIFF(day, s.created_date, ISNULL(s.delivery_date, GETDATE())) as days_in_transit
FROM [dbo].[Shipments] s;

-- Create view for carrier performance
CREATE VIEW [dbo].[CarrierPerformance] AS
SELECT 
    carrier,
    COUNT(*) as total_shipments,
    SUM(CASE WHEN status = 'Delivered' THEN 1 ELSE 0 END) as delivered_shipments,
    AVG(CASE WHEN status = 'Delivered' 
        THEN DATEDIFF(day, created_date, delivery_date) 
        ELSE NULL END) as avg_delivery_days,
    SUM(CASE WHEN sla_compliance = 'SLA Met' THEN 1 ELSE 0 END) as sla_met_count,
    CAST(SUM(CASE WHEN sla_compliance = 'SLA Met' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as sla_percentage
FROM [dbo].[ShipmentDashboard]
GROUP BY carrier;

PRINT 'Shipment Tracking Database setup completed successfully!';
