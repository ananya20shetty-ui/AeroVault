-- AeroVault X Airline Reservation Database Schema
-- Database: airline_reservation_system
-- Advanced DBMS concepts included: normalization, views, triggers, procedures, transactions

DROP DATABASE IF EXISTS airline_reservation_system;
CREATE DATABASE airline_reservation_system;
USE airline_reservation_system;

-- Airport master data
CREATE TABLE airports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(6) NOT NULL UNIQUE,
    name VARCHAR(120) NOT NULL,
    city VARCHAR(80) NOT NULL,
    country VARCHAR(80) NOT NULL,
    weather VARCHAR(120) NOT NULL,
    INDEX idx_airport_code(code)
);

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(140) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(140) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE flights (
    id INT AUTO_INCREMENT PRIMARY KEY,
    flight_number VARCHAR(20) NOT NULL UNIQUE,
    airline VARCHAR(80) NOT NULL,
    origin_airport VARCHAR(6) NOT NULL,
    destination_airport VARCHAR(6) NOT NULL,
    departure_date DATE NOT NULL,
    departure_time TIME NOT NULL,
    arrival_time TIME NOT NULL,
    duration DECIMAL(4,1) NOT NULL,
    base_price DECIMAL(8,2) NOT NULL,
    total_seats INT NOT NULL DEFAULT 42,
    seats_available INT NOT NULL DEFAULT 42,
    status VARCHAR(30) NOT NULL DEFAULT 'On time',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (origin_airport) REFERENCES airports(code),
    FOREIGN KEY (destination_airport) REFERENCES airports(code),
    INDEX idx_route(origin_airport, destination_airport)
);

CREATE TABLE reservations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    flight_id INT NOT NULL,
    seat_number VARCHAR(6) NOT NULL,
    travel_class VARCHAR(32) NOT NULL,
    passengers INT NOT NULL,
    total_fare DECIMAL(9,2) NOT NULL,
    refund_amount DECIMAL(9,2) DEFAULT 0,
    status VARCHAR(30) NOT NULL DEFAULT 'Confirmed',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (flight_id) REFERENCES flights(id),
    INDEX idx_user_reservation(user_id),
    INDEX idx_flight_reservation(flight_id)
);

CREATE TABLE payments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reservation_id INT NOT NULL,
    amount DECIMAL(9,2) NOT NULL,
    method VARCHAR(40) NOT NULL,
    status VARCHAR(40) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (reservation_id) REFERENCES reservations(id)
);

CREATE TABLE cancellations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    reservation_id INT NOT NULL,
    refund_amount DECIMAL(9,2) NOT NULL,
    cancelled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (reservation_id) REFERENCES reservations(id)
);

CREATE TABLE seat_allocations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    flight_id INT NOT NULL,
    reservation_id INT NOT NULL,
    seat_number VARCHAR(6) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'booked',
    FOREIGN KEY (flight_id) REFERENCES flights(id),
    FOREIGN KEY (reservation_id) REFERENCES reservations(id),
    UNIQUE KEY unique_seat(flight_id, seat_number)
);

CREATE TABLE loyalty_points (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    points INT NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE search_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    origin VARCHAR(6) NOT NULL,
    destination VARCHAR(6) NOT NULL,
    travel_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    INDEX idx_search_user(user_id)
);

-- Sample data with premium airline routes
INSERT INTO airports (code, name, city, country, weather) VALUES
('DXB', 'Dubai International', 'Dubai', 'UAE', 'Sunny, 34°C'),
('LHR', 'Heathrow Airport', 'London', 'UK', 'Cloudy, 18°C'),
('JFK', 'John F. Kennedy', 'New York', 'USA', 'Clear, 23°C'),
('DOH', 'Hamad Intl', 'Doha', 'Qatar', 'Warm, 31°C'),
('SIN', 'Changi Airport', 'Singapore', 'Singapore', 'Humid, 29°C'),
('CDG', 'Charles de Gaulle', 'Paris', 'France', 'Rainy, 15°C');

INSERT INTO admins (name, email, password) VALUES
('AeroVault Admin', 'admin@aerovault.com', 'pbkdf2:sha256:600000$IqOWi6fyUjn3T94G$43c325a2d07f8567719e49eba9428f00cffad3f173bae01bfcc1790b47fa2f50');

INSERT INTO users (name, email, password) VALUES
('Nia Carter', 'nia.carter@example.com', 'pbkdf2:sha256:600000$MCGquZd6qJ9CIv9y$aaaaf3a0511b19e5ae542437dc67d22e101d99cd141445689c7dfc8e960bc2ac'),
('Rahul Sharma', 'rahul.sharma@example.com', 'pbkdf2:sha256:600000$O9NwPfAod8sVEy0X$b324e142957860def812f30fb6d7bbc05702a8ec172802db3360b2df51ebd178');

INSERT INTO flights (flight_number, airline, origin_airport, destination_airport, departure_date, departure_time, arrival_time, duration, base_price, total_seats, seats_available, status) VALUES
('AVX 112', 'AeroVault X', 'DXB', 'LHR', '2026-09-14', '22:30:00', '04:10:00', 7.5, 1149.00, 42, 32, 'On time'),
('SKM 215', 'SkyMatrix', 'JFK', 'DOH', '2026-09-16', '19:10:00', '15:45:00', 12.5, 899.00, 42, 28, 'Delayed'),
('LWX 330', 'LuxeWings', 'SIN', 'DXB', '2026-09-20', '02:15:00', '06:30:00', 7.2, 799.00, 42, 18, 'On time'),
('NAV 505', 'NovaAir', 'CDG', 'JFK', '2026-09-22', '11:00:00', '14:10:00', 8.1, 1099.00, 42, 22, 'On time');

INSERT INTO loyalty_points (user_id, points) VALUES
(1, 560),
(2, 280);

INSERT INTO search_history (user_id, origin, destination, travel_date) VALUES
(1, 'DXB', 'LHR', '2026-09-14'),
(1, 'JFK', 'DOH', '2026-09-16'),
(2, 'SIN', 'DXB', '2026-09-20');

-- Views for analytics
CREATE VIEW view_top_routes AS
SELECT f.origin_airport, f.destination_airport, COUNT(r.id) AS bookings
FROM reservations r
JOIN flights f ON r.flight_id=f.id
GROUP BY f.origin_airport, f.destination_airport
ORDER BY bookings DESC;

CREATE VIEW view_active_users AS
SELECT id, name, email FROM users ORDER BY created_at DESC LIMIT 10;

-- Stored procedure for revenue calculations
DELIMITER $$
CREATE PROCEDURE calculate_revenue()
BEGIN
    SELECT
        ROUND(SUM(p.amount),2) AS total_revenue,
        COUNT(DISTINCT r.user_id) AS active_customers,
        ROUND(AVG((f.total_seats - f.seats_available)/f.total_seats)*100,2) AS average_occupancy
    FROM payments p
    JOIN reservations r ON p.reservation_id=r.id
    JOIN flights f ON r.flight_id=f.id;
END$$
DELIMITER ;

-- Trigger to update flight availability after reservation insert
DELIMITER $$
CREATE TRIGGER trg_update_seats_after_reservation
AFTER INSERT ON reservations
FOR EACH ROW
BEGIN
    UPDATE flights SET seats_available = seats_available - 1 WHERE id = NEW.flight_id;
END$$
DELIMITER ;

-- Trigger to restore seat after cancellation
DELIMITER $$
CREATE TRIGGER trg_restore_seat_after_cancellation
AFTER UPDATE ON reservations
FOR EACH ROW
BEGIN
    IF NEW.status = 'Cancelled' AND OLD.status <> 'Cancelled' THEN
        UPDATE flights SET seats_available = seats_available + 1 WHERE id = NEW.flight_id;
        INSERT INTO cancellations (reservation_id, refund_amount) VALUES (NEW.id, NEW.refund_amount);
    END IF;
END$$
DELIMITER ;

-- Sample queries for exam demonstration
-- SELECT u.name, f.flight_number, r.total_fare FROM reservations r JOIN users u ON r.user_id=u.id JOIN flights f ON r.flight_id=f.id WHERE u.email='nia.carter@example.com';
-- SELECT origin, destination, COUNT(*) FROM search_history WHERE user_id=1 GROUP BY origin, destination;
-- SELECT * FROM view_top_routes;
-- CALL calculate_revenue();

-- ER Diagram Explanation:
-- users -> reservations (1:M), flights -> reservations (1:M), reservations -> payments (1:1), flights -> seat_allocations (1:M), users -> search_history (1:M).
-- Normalization level: 3NF with atomic airport codes, separate lookup tables, and no repeating groups.
