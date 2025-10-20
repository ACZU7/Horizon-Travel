-- Create the database
CREATE DATABASE IF NOT EXISTS horizontravel;
USE horizontravel;

-- Users Table
DROP TABLE IF EXISTS users;
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(64) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(128) NOT NULL,
    usertype ENUM('standard', 'admin') DEFAULT 'standard',
    is_active BOOLEAN DEFAULT TRUE
);

-- Admins Table
DROP TABLE IF EXISTS admins;
CREATE TABLE admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(64) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(128) NOT NULL
);

-- Routes Table
DROP TABLE IF EXISTS routes;
CREATE TABLE routes (
    idRoutes INT AUTO_INCREMENT PRIMARY KEY,
    deptCity VARCHAR(45) NOT NULL,
    deptTime TIME NOT NULL,
    arrivCity VARCHAR(45) NOT NULL,
    arrivTime TIME NOT NULL,
    stFare DOUBLE NOT NULL, -- Standard fare
    businessFare DOUBLE NOT NULL DEFAULT 0, -- Business class fare
    economyFare DOUBLE NOT NULL DEFAULT 0, -- Economy class fare
    totalSeats INT DEFAULT 100, -- Total seats for the journey
    businessSeats INT DEFAULT 20, -- 20% of total seats
    economySeats INT DEFAULT 80, -- 80% of total seats
    mode ENUM('Air', 'Coach', 'Train') NOT NULL DEFAULT 'Air'
);

-- Populate the new columns in the Routes Table
UPDATE routes
SET businessFare = stFare * 2,
    economyFare = stFare,
    businessSeats = ROUND(totalSeats * 0.20),
    economySeats = ROUND(totalSeats * 0.80);

-- Bookings Table
DROP TABLE IF EXISTS bookings;
CREATE TABLE bookings (
    idBooking INT AUTO_INCREMENT PRIMARY KEY,
    deptDate DATE NOT NULL,
    arrivDate DATE NOT NULL,
    idRoutes INT NOT NULL,
    noOfSeats INT NOT NULL DEFAULT 1,
    totFare DOUBLE NOT NULL,
    discount DOUBLE DEFAULT 0, -- Discount percentage
    cancellationFee DOUBLE DEFAULT 0, -- Cancellation fee
    status ENUM('Pending', 'Confirmed', 'Cancelled') DEFAULT 'Pending',
    user_id INT NOT NULL,
    FOREIGN KEY (idRoutes) REFERENCES routes(idRoutes),
    FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- Payments Table
DROP TABLE IF EXISTS payments;
CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    payment_method ENUM('Credit Card', 'Debit Card', 'Wallet', 'Bank Transfer') NOT NULL,
    transaction_id VARCHAR(100) UNIQUE NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(idBooking)
);

-- Feedback Table
DROP TABLE IF EXISTS feedback;
CREATE TABLE feedback (
    feedback_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    booking_id INT,
    rating INT CHECK (rating BETWEEN 1 AND 5),
    comments TEXT,
    feedback_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (booking_id) REFERENCES bookings(idBooking)
);

-- Operators Table
DROP TABLE IF EXISTS operators;
CREATE TABLE operators (
    operator_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    contact_info VARCHAR(255)
);

-- Transport Modes Table
DROP TABLE IF EXISTS transport_modes;
CREATE TABLE transport_modes (
    mode_id INT AUTO_INCREMENT PRIMARY KEY,
    mode_name VARCHAR(50) NOT NULL, -- e.g., Train, Coach, Airplane
    operator_id INT,
    capacity INT,
    FOREIGN KEY (operator_id) REFERENCES operators(operator_id)
);

-- Sample Data for Routes
INSERT INTO routes (deptCity, deptTime, arrivCity, arrivTime, stFare, businessFare, economyFare) VALUES
('Bristol', '09:00:00', 'Newcastle', '10:15:00', 90.00, 180.00, 90.00),
('Bristol', '12:30:00', 'Manchester', '13:30:00', 80.00, 160.00, 80.00),
('Bristol', '06:20:00', 'Manchester', '07:20:00', 80.00, 160.00, 80.00),
('Bristol', '08:40:00', 'Glasgow', '09:45:00', 110.00, 220.00, 110.00),
('Bristol', '07:40:00', 'London', '08:20:00', 80.00, 160.00, 80.00),
('Glasgow', '14:30:00', 'Newcastle', '15:45:00', 100.00, 200.00, 100.00),
('Birmingham', '17:00:00', 'Newcastle', '17:45:00', 100.00, 200.00, 100.00),
('Southampton', '12:00:00', 'Manchester', '13:30:00', 90.00, 180.00, 90.00),
('Cardiff', '07:00:00', 'Edinburgh', '08:30:00', 90.00, 180.00, 90.00),
('Edinburgh', '18:30:00', 'Cardiff', '20:00:00', 90.00, 180.00, 90.00),
('Manchester', '13:20:00', 'Bristol', '14:20:00', 80.00, 160.00, 80.00),
('Manchester', '18:25:00', 'Bristol', '19:30:00', 80.00, 160.00, 80.00),
('Manchester', '12:20:00', 'Glasgow', '13:30:00', 100.00, 200.00, 100.00),
('Manchester', '19:00:00', 'Southampton', '20:30:00', 90.00, 180.00, 90.00),
('London', '13:00:00', 'Manchester', '14:00:00', 100.00, 200.00, 100.00),
('Newcastle', '17:45:00', 'Bristol', '19:00:00', 90.00, 180.00, 90.00),
('Newcastle', '16:15:00', 'Manchester', '17:05:00', 100.00, 200.00, 100.00),
('Newcastle', '07:00:00', 'Birmingham', '07:45:00', 100.00, 200.00, 100.00),
('Portsmouth', '12:00:00', 'Dundee', '14:00:00', 120.00, 240.00, 120.00),
('Dundee', '10:00:00', 'Portsmouth', '12:00:00', 120.00, 240.00, 120.00),
('Aberdeen', '08:00:00', 'Portsmouth', '09:30:00', 100.00, 200.00, 100.00),
('Birmingham', '17:00:00', 'Newcastle', '17:45:00', 100.00, 200.00, 100.00);



# Student Name: Omar Abdelatty
# Studenet ID:23077327