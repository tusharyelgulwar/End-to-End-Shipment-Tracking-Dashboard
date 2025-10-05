"""
Sample Data Generator for Shipment Tracking Dashboard
Generates realistic test data for development and testing
"""

import random
import pandas as pd
from datetime import datetime, timedelta
import json
import pyodbc
from typing import List, Dict

class ShipmentDataGenerator:
    """Generate realistic shipment data for testing"""
    
    def __init__(self, db_connection=None):
        self.db_connection = db_connection
        
        # Sample data pools
        self.carriers = ['fedex', 'ups', 'dhl']
        self.service_types = ['Express', 'Ground', 'Standard', 'Next Day Air', '2-Day Air']
        self.cities = [
            'New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix', 'Philadelphia',
            'San Antonio', 'San Diego', 'Dallas', 'San Jose', 'Austin', 'Jacksonville',
            'Fort Worth', 'Columbus', 'Charlotte', 'San Francisco', 'Indianapolis',
            'Seattle', 'Denver', 'Washington', 'Boston', 'El Paso', 'Nashville',
            'Detroit', 'Oklahoma City', 'Portland', 'Las Vegas', 'Memphis', 'Louisville'
        ]
        
        self.statuses = [
            'Picked Up', 'In Transit', 'Out for Delivery', 'Delivered', 'Exception',
            'Delay', 'Customs Clearance', 'At Destination', 'Ready for Pickup'
        ]
        
        self.customer_names = [
            'Acme Corporation', 'TechStart Inc', 'Global Trading Co', 'Premium Logistics',
            'Express Shipping LLC', 'Reliable Transport', 'Swift Delivery Co',
            'United Parcel Service', 'FastTrack Solutions', 'Metro Shipping'
        ]
    
    def generate_tracking_number(self, carrier: str) -> str:
        """Generate realistic tracking numbers based on carrier"""
        if carrier == 'fedex':
            return f"FX{random.randint(1000000000, 9999999999)}"
        elif carrier == 'ups':
            return f"1Z{random.randint(100000000, 999999999)}{random.randint(100000000, 999999999)}"
        elif carrier == 'dhl':
            return f"DHL{random.randint(1000000000, 9999999999)}"
        else:
            return f"TRK{random.randint(1000000000, 9999999999)}"
    
    def generate_shipment_data(self, count: int = 100) -> List[Dict]:
        """Generate sample shipment data"""
        shipments = []
        
        for i in range(count):
            carrier = random.choice(self.carriers)
            tracking_number = self.generate_tracking_number(carrier)
            
            # Random dates within last 30 days
            created_date = datetime.now() - timedelta(days=random.randint(0, 30))
            last_update = created_date + timedelta(hours=random.randint(1, 72))
            
            # Determine status and delivery date
            status = random.choice(self.statuses)
            delivery_date = None
            sla_status = 'Unknown'
            
            if status == 'Delivered':
                delivery_date = last_update
                sla_status = 'Delivered'
            elif status in ['In Transit', 'Out for Delivery', 'At Destination']:
                sla_status = 'On Track'
                delivery_date = last_update + timedelta(days=random.randint(1, 5))
            elif status in ['Exception', 'Delay']:
                sla_status = 'At Risk'
                delivery_date = last_update + timedelta(days=random.randint(3, 10))
            else:
                sla_status = 'Unknown'
                delivery_date = last_update + timedelta(days=random.randint(1, 7))
            
            shipment = {
                'tracking_number': tracking_number,
                'carrier': carrier,
                'created_date': created_date,
                'last_update': last_update,
                'status': status,
                'location': random.choice(self.cities),
                'delivery_date': delivery_date,
                'sla_status': sla_status,
                'customer_name': random.choice(self.customer_names),
                'origin': random.choice(self.cities),
                'destination': random.choice(self.cities),
                'service_type': random.choice(self.service_types),
                'weight': round(random.uniform(0.5, 50.0), 2),
                'dimensions': f"{random.randint(6, 24)}x{random.randint(4, 18)}x{random.randint(2, 12)}"
            }
            
            shipments.append(shipment)
        
        return shipments
    
    def generate_shipment_events(self, shipments: List[Dict]) -> List[Dict]:
        """Generate shipment event history"""
        events = []
        
        for shipment in shipments:
            tracking_number = shipment['tracking_number']
            carrier = shipment['carrier']
            created_date = shipment['created_date']
            delivery_date = shipment['delivery_date']
            
            # Generate events based on shipment timeline
            event_sequence = [
                ('Picked Up', created_date, shipment['origin'], 'Package picked up from sender'),
                ('In Transit', created_date + timedelta(hours=random.randint(2, 12)), 
                 random.choice(self.cities), 'Package in transit to destination'),
            ]
            
            if shipment['status'] == 'Delivered':
                event_sequence.append(('Delivered', delivery_date, shipment['destination'], 
                                     'Package delivered to recipient'))
            elif shipment['status'] in ['Exception', 'Delay']:
                event_sequence.append(('Exception', created_date + timedelta(hours=random.randint(24, 48)),
                                     random.choice(self.cities), 'Delivery exception occurred'))
            
            for event_status, event_date, location, description in event_sequence:
                event = {
                    'tracking_number': tracking_number,
                    'event_date': event_date,
                    'event_status': event_status,
                    'location': location,
                    'description': description,
                    'carrier': carrier
                }
                events.append(event)
        
        return events
    
    def save_to_database(self, shipments: List[Dict], events: List[Dict]):
        """Save generated data to SQL Server database"""
        if not self.db_connection:
            print("No database connection available")
            return
        
        try:
            cursor = self.db_connection.cursor()
            
            # Insert shipments
            for shipment in shipments:
                query = """
                INSERT INTO [dbo].[Shipments] 
                (tracking_number, carrier, created_date, last_update, status, location, 
                 delivery_date, sla_status, customer_name, origin, destination, 
                 service_type, weight, dimensions)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """
                cursor.execute(query, (
                    shipment['tracking_number'], shipment['carrier'], shipment['created_date'],
                    shipment['last_update'], shipment['status'], shipment['location'],
                    shipment['delivery_date'], shipment['sla_status'], shipment['customer_name'],
                    shipment['origin'], shipment['destination'], shipment['service_type'],
                    shipment['weight'], shipment['dimensions']
                ))
            
            # Insert events
            for event in events:
                query = """
                INSERT INTO [dbo].[ShipmentEvents] 
                (tracking_number, event_date, event_status, location, description, carrier)
                VALUES (?, ?, ?, ?, ?, ?)
                """
                cursor.execute(query, (
                    event['tracking_number'], event['event_date'], event['event_status'],
                    event['location'], event['description'], event['carrier']
                ))
            
            self.db_connection.commit()
            print(f"Successfully inserted {len(shipments)} shipments and {len(events)} events")
            
        except Exception as e:
            print(f"Database error: {e}")
            self.db_connection.rollback()
    
    def save_to_excel(self, shipments: List[Dict], events: List[Dict], filename: str = 'shipment_data.xlsx'):
        """Save generated data to Excel file"""
        try:
            with pd.ExcelWriter(filename, engine='xlsxwriter') as writer:
                # Shipments sheet
                df_shipments = pd.DataFrame(shipments)
                df_shipments.to_excel(writer, sheet_name='Shipments', index=False)
                
                # Events sheet
                df_events = pd.DataFrame(events)
                df_events.to_excel(writer, sheet_name='Events', index=False)
                
                # Summary sheet
                summary_data = {
                    'Metric': ['Total Shipments', 'Total Events', 'Carriers', 'Customers'],
                    'Value': [
                        len(shipments),
                        len(events),
                        len(set(s['carrier'] for s in shipments)),
                        len(set(s['customer_name'] for s in shipments))
                    ]
                }
                df_summary = pd.DataFrame(summary_data)
                df_summary.to_excel(writer, sheet_name='Summary', index=False)
            
            print(f"Data saved to {filename}")
            
        except Exception as e:
            print(f"Excel save error: {e}")
    
    def generate_json_api_response(self, tracking_number: str, carrier: str) -> Dict:
        """Generate mock API response for testing"""
        base_response = {
            'tracking_number': tracking_number,
            'carrier': carrier,
            'timestamp': datetime.now().isoformat(),
            'status': random.choice(self.statuses),
            'location': random.choice(self.cities),
            'events': []
        }
        
        # Generate mock events
        event_count = random.randint(2, 5)
        for i in range(event_count):
            event_date = datetime.now() - timedelta(hours=random.randint(1, 72))
            event = {
                'timestamp': event_date.isoformat(),
                'status': random.choice(self.statuses[:4]),  # Use common statuses
                'location': random.choice(self.cities),
                'description': f"Package {random.choice(['processed', 'scanned', 'moved', 'delivered'])}"
            }
            base_response['events'].append(event)
        
        return base_response

def main():
    """Generate sample data for testing"""
    generator = ShipmentDataGenerator()
    
    print("Generating sample shipment data...")
    shipments = generator.generate_shipment_data(100)
    events = generator.generate_shipment_events(shipments)
    
    # Save to Excel
    generator.save_to_excel(shipments, events, 'sample_shipment_data.xlsx')
    
    # Generate sample API responses
    api_responses = []
    for shipment in shipments[:5]:  # Generate 5 sample API responses
        response = generator.generate_json_api_response(
            shipment['tracking_number'], 
            shipment['carrier']
        )
        api_responses.append(response)
    
    # Save API responses to JSON
    with open('sample_api_responses.json', 'w') as f:
        json.dump(api_responses, f, indent=2, default=str)
    
    print("Sample data generation completed!")
    print(f"Generated {len(shipments)} shipments and {len(events)} events")
    print("Files created:")
    print("- sample_shipment_data.xlsx")
    print("- sample_api_responses.json")

if __name__ == "__main__":
    main()
