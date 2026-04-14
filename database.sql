-- ============================================
-- RAILWAY RESERVATION SYSTEM DATABASE
-- ============================================

DROP DATABASE IF EXISTS RailwayDB;
CREATE DATABASE RailwayDB;
USE RailwayDB;

-- ============================================
-- TABLES
-- ============================================

CREATE TABLE Trains (
    train_id INT PRIMARY KEY AUTO_INCREMENT,
    train_name VARCHAR(100) NOT NULL,
    source VARCHAR(100) NOT NULL,
    destination VARCHAR(100) NOT NULL,
    total_seats INT CHECK (total_seats > 0),
    departure_time TIME NOT NULL,
    arrival_time TIME NOT NULL
);

CREATE TABLE Passengers (
    passenger_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    age INT CHECK (age > 0),
    contact VARCHAR(15) UNIQUE,
    email VARCHAR(100) UNIQUE
);

CREATE TABLE Seats (
    seat_id INT PRIMARY KEY AUTO_INCREMENT,
    train_id INT,
    seat_number INT,
    journey_date DATE,
    is_available BOOLEAN DEFAULT TRUE,
    UNIQUE (train_id, seat_number, journey_date),
    FOREIGN KEY (train_id) REFERENCES Trains(train_id)
);

CREATE TABLE Bookings (
    booking_id INT PRIMARY KEY AUTO_INCREMENT,
    passenger_id INT,
    train_id INT,
    seat_number INT,
    journey_date DATE,
    booking_date DATE,
    status ENUM('Confirmed','Waitlisted','Cancelled') DEFAULT 'Confirmed',
    FOREIGN KEY (passenger_id) REFERENCES Passengers(passenger_id),
    FOREIGN KEY (train_id) REFERENCES Trains(train_id)
);

CREATE TABLE Payments (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,
    booking_id INT UNIQUE,
    amount DECIMAL(10,2) CHECK (amount > 0),
    payment_date DATE,
    payment_mode VARCHAR(50),
    FOREIGN KEY (booking_id) REFERENCES Bookings(booking_id)
);

CREATE TABLE Cancellations (
    cancel_id INT PRIMARY KEY AUTO_INCREMENT,
    booking_id INT UNIQUE,
    cancel_date DATE,
    refund_amount DECIMAL(10,2),
    FOREIGN KEY (booking_id) REFERENCES Bookings(booking_id)
);

-- ============================================
-- SAMPLE DATA
-- ============================================

INSERT INTO Trains 
(train_name, source, destination, total_seats, departure_time, arrival_time)
VALUES
('Express 101','Chennai','Mumbai',100,'06:00:00','20:00:00'),
('Rajdhani 202','Delhi','Kolkata',120,'08:30:00','18:00:00'),
('Shatabdi 303','Bangalore','Hyderabad',80,'10:00:00','16:00:00'),
('Duronto 404','Mumbai','Delhi',150,'22:00:00','10:00:00');

INSERT INTO Passengers (name, age, contact, email)
VALUES
('Arjun Kumar',22,'9876543210','arjun@email.com'),
('Priya Sharma',25,'9123456780','priya@email.com'),
('Rahul Mehta',30,'9988776655','rahul@email.com'),
('Sneha Reddy',28,'9001122334','sneha@email.com'),
('Vikram Singh',35,'9871234560','vikram@email.com');

INSERT INTO Seats (train_id, seat_number, journey_date, is_available)
VALUES
(1,1,'2025-06-01',TRUE),(1,2,'2025-06-01',TRUE),(1,3,'2025-06-01',TRUE),
(1,4,'2025-06-01',TRUE),(1,5,'2025-06-01',TRUE),

(2,1,'2025-06-01',TRUE),(2,2,'2025-06-01',TRUE),(2,3,'2025-06-01',TRUE),
(2,4,'2025-06-01',TRUE),(2,5,'2025-06-01',TRUE),

(3,1,'2025-06-01',TRUE),(3,2,'2025-06-01',TRUE),(3,3,'2025-06-01',TRUE),
(3,4,'2025-06-01',TRUE),(3,5,'2025-06-01',TRUE),

(4,1,'2025-06-01',TRUE),(4,2,'2025-06-01',TRUE),(4,3,'2025-06-01',TRUE),
(4,4,'2025-06-01',TRUE),(4,5,'2025-06-01',TRUE);

-- ============================================
-- PROCEDURES
-- ============================================

DELIMITER $$

CREATE PROCEDURE Book_Ticket(
    IN p_passenger_id INT,
    IN p_train_id INT,
    IN p_seat_number INT,
    IN p_journey_date DATE,
    IN p_amount DECIMAL(10,2),
    IN p_payment_mode VARCHAR(50)
)
BEGIN
    DECLARE new_booking_id INT;

    INSERT INTO Bookings (passenger_id, train_id, seat_number,
                            journey_date, booking_date, status)
    VALUES (p_passenger_id, p_train_id, p_seat_number,
            p_journey_date, CURDATE(), 'Confirmed');

    SET new_booking_id = LAST_INSERT_ID();

    INSERT INTO Payments (booking_id, amount, payment_date, payment_mode)
    VALUES (new_booking_id, p_amount, CURDATE(), p_payment_mode);
END$$

CREATE PROCEDURE Cancel_Ticket(
    IN p_booking_id INT,
    IN p_refund_amount DECIMAL(10,2)
)
BEGIN
    INSERT INTO Cancellations (booking_id, cancel_date, refund_amount)
    VALUES (p_booking_id, CURDATE(), p_refund_amount);
END$$

DELIMITER ;

-- ============================================
-- TRIGGERS
-- ============================================

DELIMITER $$

CREATE TRIGGER after_booking
AFTER INSERT ON Bookings
FOR EACH ROW
BEGIN
    UPDATE Seats
    SET is_available = 0
    WHERE train_id = NEW.train_id
        AND seat_number = NEW.seat_number
        AND journey_date = NEW.journey_date;
END$$

CREATE TRIGGER after_cancellation
AFTER INSERT ON Cancellations
FOR EACH ROW
BEGIN
    UPDATE Seats s
    JOIN Bookings b ON b.booking_id = NEW.booking_id
    SET s.is_available = 1
    WHERE s.train_id = b.train_id
        AND s.seat_number = b.seat_number
        AND s.journey_date = b.journey_date;

    UPDATE Bookings
    SET status = 'Cancelled'
    WHERE booking_id = NEW.booking_id;
END$$

CREATE TRIGGER before_booking_check
BEFORE INSERT ON Bookings
FOR EACH ROW
BEGIN
    DECLARE seat_status INT DEFAULT 1;

    SELECT is_available INTO seat_status
    FROM Seats
    WHERE train_id = NEW.train_id
        AND seat_number = NEW.seat_number
        AND journey_date = NEW.journey_date
    LIMIT 1;

    IF seat_status = 0 OR seat_status IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Seat not available';
    END IF;
END$$

DELIMITER ;