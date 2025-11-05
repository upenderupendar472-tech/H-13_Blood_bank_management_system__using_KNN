import mysql.connector
from datetime import datetime
import json

class DatabaseManager:
    def __init__(self):
        self.config = {
            'host': 'localhost',
            'user': 'root',
            'password': '',
            'database': 'blood_bank_system'
        }
        self.create_tables()
    
    def get_connection(self):
        return mysql.connector.connect(**self.config)
    
    def create_tables(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create donors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS donors (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                blood_group VARCHAR(3) NOT NULL,
                email VARCHAR(100) UNIQUE,
                phone VARCHAR(15),
                location VARCHAR(100),
                age INT,
                last_donation_date DATE,
                health_status VARCHAR(20) DEFAULT 'Good',
                is_available BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create blood requests table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS blood_requests (
                id INT AUTO_INCREMENT PRIMARY KEY,
                patient_name VARCHAR(100) NOT NULL,
                blood_group VARCHAR(3) NOT NULL,
                units_required INT NOT NULL,
                hospital VARCHAR(100),
                urgency VARCHAR(20) DEFAULT 'Normal',
                contact_number VARCHAR(15),
                location VARCHAR(100),
                status VARCHAR(20) DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create blood inventory table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS blood_inventory (
                id INT AUTO_INCREMENT PRIMARY KEY,
                blood_group VARCHAR(3) NOT NULL,
                units_available INT DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Initialize blood inventory
        blood_groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
        for bg in blood_groups:
            cursor.execute('''
                INSERT IGNORE INTO blood_inventory (blood_group, units_available) 
                VALUES (%s, %s)
            ''', (bg, 0))
        
        conn.commit()
        cursor.close()
        conn.close()
    
    def register_donor(self, name, blood_group, email, phone, location, age, last_donation_date=None, health_status='Good'):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO donors (name, blood_group, email, phone, location, age, last_donation_date, health_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ''', (name, blood_group, email, phone, location, age, last_donation_date, health_status))
        
        donor_id = cursor.lastrowid
        conn.commit()
        cursor.close()
        conn.close()
        return donor_id
    
    def get_eligible_donors(self, blood_group):
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('''
            SELECT * FROM donors 
            WHERE is_available = TRUE 
            AND health_status IN ('Excellent', 'Good', 'Fair')
            ORDER BY last_donation_date ASC
        ''')
        
        donors = cursor.fetchall()
        
        # Convert dates to string for JSON serialization
        for donor in donors:
            if donor['last_donation_date']:
                donor['last_donation_date'] = donor['last_donation_date'].strftime('%Y-%m-%d')
            if donor['created_at']:
                donor['created_at'] = donor['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.close()
        conn.close()
        return donors
    
    def get_blood_inventory(self):
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('SELECT * FROM blood_inventory')
        inventory = cursor.fetchall()
        
        for item in inventory:
            if item['last_updated']:
                item['last_updated'] = item['last_updated'].strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.close()
        conn.close()
        return inventory
    
    def create_blood_request(self, patient_name, blood_group, units_required, hospital, urgency, contact_number, location):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO blood_requests (patient_name, blood_group, units_required, hospital, urgency, contact_number, location)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        ''', (patient_name, blood_group, units_required, hospital, urgency, contact_number, location))
        
        request_id = cursor.lastrowid
        conn.commit()
        cursor.close()
        conn.close()
        return request_id
    
    def get_all_donors(self):
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('SELECT * FROM donors ORDER BY created_at DESC')
        donors = cursor.fetchall()
        
        for donor in donors:
            if donor['last_donation_date']:
                donor['last_donation_date'] = donor['last_donation_date'].strftime('%Y-%m-%d')
            if donor['created_at']:
                donor['created_at'] = donor['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.close()
        conn.close()
        return donors
    
    def get_all_requests(self):
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('SELECT * FROM blood_requests ORDER BY created_at DESC')
        requests = cursor.fetchall()
        
        for req in requests:
            if req['created_at']:
                req['created_at'] = req['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.close()
        conn.close()
        return requests