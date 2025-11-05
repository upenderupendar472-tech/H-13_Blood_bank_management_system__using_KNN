-- Create database
CREATE DATABASE IF NOT EXISTS blood_bank_system;
USE blood_bank_system;

-- Donors table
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
);

-- Blood requests table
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
);

-- Blood inventory table
CREATE TABLE IF NOT EXISTS blood_inventory (
    id INT AUTO_INCREMENT PRIMARY KEY,
    blood_group VARCHAR(3) NOT NULL,
    units_available INT DEFAULT 0,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Insert initial blood groups
INSERT IGNORE INTO blood_inventory (blood_group, units_available) VALUES
('A+', 0),
('A-', 0),
('B+', 0),
('B-', 0),
('AB+', 0),
('AB-', 0),
('O+', 0),
('O-', 0);

-- Sample data
INSERT IGNORE INTO donors (name, blood_group, email, phone, location, age, health_status) VALUES
('John Doe', 'O+', 'john.doe@email.com', '1234567890', 'New York', 28, 'Excellent'),
('Jane Smith', 'A-', 'jane.smith@email.com', '1234567891', 'New York', 32, 'Good'),
('Mike Johnson', 'B+', 'mike.johnson@email.com', '1234567892', 'Brooklyn', 25, 'Excellent'),
('Sarah Wilson', 'AB+', 'sarah.wilson@email.com', '1234567893', 'Manhattan', 30, 'Good'),
('David Brown', 'O-', 'david.brown@email.com', '1234567894', 'Queens', 35, 'Fair');

-- Sample blood requests
INSERT IGNORE INTO blood_requests (patient_name, blood_group, units_required, hospital, urgency, contact_number, location) VALUES
('Robert Taylor', 'O+', 2, 'City General Hospital', 'Emergency', '1234567895', 'New York'),
('Emily Davis', 'A-', 1, 'Metro Medical Center', 'High', '1234567896', 'Brooklyn');