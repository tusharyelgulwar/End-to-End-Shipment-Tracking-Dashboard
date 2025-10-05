"""
End-to-End Shipment Tracking Dashboard - Data Pipeline
Real-time shipment tracking using carrier APIs and SQL Server integration
"""

import requests
import pandas as pd
import json
import pyodbc
from datetime import datetime, timedelta
import logging
import time
from typing import Dict, List, Optional
import configparser
import schedule

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('shipment_tracking.log'),
        logging.StreamHandler()
    ]
)

class ShipmentTracker:
    """Main class for tracking shipments from multiple carriers"""
    
    def __init__(self, config_file: str = 'config.ini'):
        """Initialize the shipment tracker with configuration"""
        self.config = configparser.ConfigParser()
        self.config.read(config_file)
        
        # Database connection
        self.db_connection = self._get_db_connection()
        
        # Carrier API configurations
        self.carrier_apis = {
            'fedex': {
                'base_url': 'https://apis.fedex.com',
                'track_endpoint': '/track/v1/trackingnumbers',
                'headers': {
                    'Authorization': f"Bearer {self.config.get('FEDEX', 'api_key')}",
                    'Content-Type': 'application/json'
                }
            },
            'ups': {
                'base_url': 'https://onlinetools.ups.com',
                'track_endpoint': '/track/v1/details',
                'headers': {
                    'AccessLicenseNumber': self.config.get('UPS', 'api_key'),
                    'Content-Type': 'application/json'
                }
            },
            'dhl': {
                'base_url': 'https://api-eu.dhl.com',
                'track_endpoint': '/track/shipments',
                'headers': {
                    'DHL-API-Key': self.config.get('DHL', 'api_key'),
                    'Content-Type': 'application/json'
                }
            }
        }
    
    def _get_db_connection(self) -> pyodbc.Connection:
        """Establish connection to SQL Server database"""
        try:
            connection_string = (
                f"DRIVER={{{self.config.get('DATABASE', 'driver')}}};"
                f"SERVER={self.config.get('DATABASE', 'server')};"
                f"DATABASE={self.config.get('DATABASE', 'database')};"
                f"UID={self.config.get('DATABASE', 'username')};"
                f"PWD={self.config.get('DATABASE', 'password')}"
            )
            return pyodbc.connect(connection_string)
        except Exception as e:
            logging.error(f"Database connection failed: {e}")
            raise
    
    def fetch_shipment_data(self, tracking_number: str, carrier: str) -> Optional[Dict]:
        """Fetch shipment data from carrier API"""
        try:
            if carrier not in self.carrier_apis:
                logging.error(f"Unsupported carrier: {carrier}")
                return None
            
            api_config = self.carrier_apis[carrier]
            url = f"{api_config['base_url']}{api_config['track_endpoint']}"
            
            # Prepare request payload based on carrier
            if carrier == 'fedex':
                payload = {
                    "trackingInfo": [{
                        "trackingNumberInfo": {
                            "trackingNumber": tracking_number
                        }
                    }]
                }
            elif carrier == 'ups':
                payload = {
                    "TrackRequest": {
                        "Request": {
                            "RequestOption": "15"
                        },
                        "InquiryNumber": tracking_number
                    }
                }
            elif carrier == 'dhl':
                payload = {
                    "trackingNumber": tracking_number
                }
            
            response = requests.post(
                url,
                headers=api_config['headers'],
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logging.warning(f"API request failed for {carrier}: {response.status_code}")
                return None
                
        except requests.RequestException as e:
            logging.error(f"Request error for {carrier}: {e}")
            return None
        except Exception as e:
            logging.error(f"Unexpected error for {carrier}: {e}")
            return None
    
    def parse_shipment_data(self, raw_data: Dict, carrier: str, tracking_number: str) -> Dict:
        """Parse raw API data into standardized format"""
        try:
            parsed_data = {
                'tracking_number': tracking_number,
                'carrier': carrier,
                'timestamp': datetime.now(),
                'status': 'Unknown',
                'location': None,
                'delivery_date': None,
                'sla_status': 'Unknown'
            }
            
            if carrier == 'fedex':
                if 'output' in raw_data and 'completeTrackResults' in raw_data['output']:
                    track_results = raw_data['output']['completeTrackResults'][0]
                    if 'trackResults' in track_results:
                        track_info = track_results['trackResults'][0]
                        parsed_data.update({
                            'status': track_info.get('latestStatusDetail', {}).get('description', 'Unknown'),
                            'location': track_info.get('scanLocation', {}).get('city', 'Unknown'),
                            'delivery_date': track_info.get('estimatedDeliveryTimeWindow', {}).get('begins')
                        })
            
            elif carrier == 'ups':
                if 'TrackResponse' in raw_data:
                    shipment = raw_data['TrackResponse']['Shipment']
                    parsed_data.update({
                        'status': shipment.get('CurrentStatus', {}).get('Description', 'Unknown'),
                        'location': shipment.get('CurrentStatus', {}).get('City', 'Unknown'),
                        'delivery_date': shipment.get('ScheduledDeliveryDate')
                    })
            
            elif carrier == 'dhl':
                if 'shipments' in raw_data:
                    shipment = raw_data['shipments'][0]
                    parsed_data.update({
                        'status': shipment.get('status', {}).get('description', 'Unknown'),
                        'location': shipment.get('destination', {}).get('address', {}).get('city', 'Unknown'),
                        'delivery_date': shipment.get('estimatedTimeOfDelivery')
                    })
            
            # Determine SLA status
            parsed_data['sla_status'] = self._calculate_sla_status(parsed_data)
            
            return parsed_data
            
        except Exception as e:
            logging.error(f"Error parsing data for {carrier}: {e}")
            return {
                'tracking_number': tracking_number,
                'carrier': carrier,
                'timestamp': datetime.now(),
                'status': 'Error',
                'location': None,
                'delivery_date': None,
                'sla_status': 'Error'
            }
    
    def _calculate_sla_status(self, shipment_data: Dict) -> str:
        """Calculate SLA compliance status"""
        try:
            status = shipment_data.get('status', '').lower()
            if 'delivered' in status:
                return 'Delivered'
            elif 'in transit' in status or 'on the way' in status:
                return 'On Track'
            elif 'exception' in status or 'delay' in status:
                return 'At Risk'
            else:
                return 'Unknown'
        except:
            return 'Unknown'
    
    def store_shipment_data(self, shipment_data: Dict):
        """Store shipment data in SQL Server database"""
        try:
            cursor = self.db_connection.cursor()
            
            # Insert or update shipment record
            query = """
            MERGE dbo.Shipments AS target
            USING (VALUES (?, ?, ?, ?, ?, ?, ?)) AS source 
            (tracking_number, carrier, timestamp, status, location, delivery_date, sla_status)
            ON target.tracking_number = source.tracking_number
            WHEN MATCHED THEN
                UPDATE SET 
                    carrier = source.carrier,
                    last_update = source.timestamp,
                    status = source.status,
                    location = source.location,
                    delivery_date = source.delivery_date,
                    sla_status = source.sla_status
            WHEN NOT MATCHED THEN
                INSERT (tracking_number, carrier, created_date, last_update, status, location, delivery_date, sla_status)
                VALUES (source.tracking_number, source.carrier, source.timestamp, source.timestamp, 
                        source.status, source.location, source.delivery_date, source.sla_status);
            """
            
            cursor.execute(query, (
                shipment_data['tracking_number'],
                shipment_data['carrier'],
                shipment_data['timestamp'],
                shipment_data['status'],
                shipment_data['location'],
                shipment_data['delivery_date'],
                shipment_data['sla_status']
            ))
            
            self.db_connection.commit()
            logging.info(f"Stored data for tracking number: {shipment_data['tracking_number']}")
            
        except Exception as e:
            logging.error(f"Database storage error: {e}")
            self.db_connection.rollback()
    
    def process_tracking_numbers(self, tracking_numbers: List[Dict]):
        """Process multiple tracking numbers"""
        for tracking_info in tracking_numbers:
            tracking_number = tracking_info['tracking_number']
            carrier = tracking_info['carrier']
            
            logging.info(f"Processing tracking number: {tracking_number} ({carrier})")
            
            # Fetch data from API
            raw_data = self.fetch_shipment_data(tracking_number, carrier)
            
            if raw_data:
                # Parse and standardize data
                parsed_data = self.parse_shipment_data(raw_data, carrier, tracking_number)
                
                # Store in database
                self.store_shipment_data(parsed_data)
                
                # Add delay to avoid rate limiting
                time.sleep(1)
            else:
                logging.warning(f"No data received for {tracking_number}")
    
    def get_active_shipments(self) -> List[Dict]:
        """Get list of active shipments from database"""
        try:
            cursor = self.db_connection.cursor()
            query = """
            SELECT tracking_number, carrier 
            FROM dbo.Shipments 
            WHERE status NOT IN ('Delivered', 'Exception') 
            AND last_update > DATEADD(hour, -24, GETDATE())
            """
            cursor.execute(query)
            return [{'tracking_number': row[0], 'carrier': row[1]} for row in cursor.fetchall()]
        except Exception as e:
            logging.error(f"Error fetching active shipments: {e}")
            return []
    
    def run_tracking_job(self):
        """Main job to run tracking for all active shipments"""
        logging.info("Starting shipment tracking job")
        
        active_shipments = self.get_active_shipments()
        
        if active_shipments:
            self.process_tracking_numbers(active_shipments)
            logging.info(f"Completed tracking for {len(active_shipments)} shipments")
        else:
            logging.info("No active shipments found")
    
    def close_connection(self):
        """Close database connection"""
        if self.db_connection:
            self.db_connection.close()

def main():
    """Main function to run the tracking system"""
    tracker = ShipmentTracker()
    
    try:
        # Schedule the tracking job to run every 15 minutes
        schedule.every(15).minutes.do(tracker.run_tracking_job)
        
        # Run initial job
        tracker.run_tracking_job()
        
        # Keep the script running
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
            
    except KeyboardInterrupt:
        logging.info("Tracking system stopped by user")
    except Exception as e:
        logging.error(f"Tracking system error: {e}")
    finally:
        tracker.close_connection()

if __name__ == "__main__":
    main()
