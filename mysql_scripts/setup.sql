-- MySQL Setup Script
-- This script contains stored procedures, triggers, views, and other custom SQL objects

-- TRIGGERS ----------------------------------------------------------

-- Update available seats when showing is created
DELIMITER //
CREATE TRIGGER IF NOT EXISTS after_showing_insert
AFTER INSERT ON showing
FOR EACH ROW
BEGIN
    -- Get theater capacity
    DECLARE theater_capacity INT;
    SELECT capacity INTO theater_capacity FROM theater WHERE id = NEW.theater_id;
    
    -- Set available seats to theater capacity
    UPDATE showing SET available_seats = theater_capacity WHERE id = NEW.id;
END //
DELIMITER ;

-- Update available seats when booking is created
DELIMITER //
CREATE TRIGGER IF NOT EXISTS after_booking_insert
AFTER INSERT ON booking
FOR EACH ROW
BEGIN
    -- Decrease available seats
    UPDATE showing
    SET available_seats = available_seats - NEW.num_seats
    WHERE id = NEW.showing_id;
END //
DELIMITER ;

-- Update available seats when booking is cancelled
DELIMITER //
CREATE TRIGGER IF NOT EXISTS after_booking_update
AFTER UPDATE ON booking
FOR EACH ROW
BEGIN
    -- If status changed from active to cancelled
    IF OLD.status = 'active' AND NEW.status = 'cancelled' THEN
        -- Increase available seats
        UPDATE showing
        SET available_seats = available_seats + OLD.num_seats
        WHERE id = OLD.showing_id;
    END IF;
END //
DELIMITER ;

-- STORED PROCEDURES --------------------------------------------------

-- Get upcoming movies with available seats
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS get_upcoming_movies()
BEGIN
    SELECT DISTINCT m.*
    FROM movie m
    JOIN showing s ON m.id = s.movie_id
    WHERE s.showing_time > NOW() AND s.available_seats > 0
    ORDER BY s.showing_time;
END //
DELIMITER ;

-- Get showings for a movie with seat availability
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS get_movie_showings(IN movie_id_param INT)
BEGIN
    SELECT s.*, t.name AS theater_name, t.capacity
    FROM showing s
    JOIN theater t ON s.theater_id = t.id
    WHERE s.movie_id = movie_id_param AND s.showing_time > NOW()
    ORDER BY s.showing_time;
END //
DELIMITER ;

-- Check seat availability for a showing
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS check_seats_available(
    IN showing_id_param INT,
    IN num_seats_param INT,
    OUT result BOOLEAN
)
BEGIN
    DECLARE available INT;
    
    -- Get available seats
    SELECT available_seats INTO available 
    FROM showing
    WHERE id = showing_id_param;
    
    -- Check if enough seats are available
    IF available >= num_seats_param THEN
        SET result = TRUE;
    ELSE
        SET result = FALSE;
    END IF;
END //
DELIMITER ;

-- Book seats for a showing
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS book_seats(
    IN user_id_param INT,
    IN showing_id_param INT,
    IN num_seats_param INT,
    IN seat_numbers_param VARCHAR(255),
    OUT booking_id INT
)
BEGIN
    DECLARE is_available BOOLEAN;
    DECLARE ticket_price FLOAT;
    DECLARE total_price_calculated FLOAT;
    
    -- Start transaction
    START TRANSACTION;
    
    -- Check if seats are available
    CALL check_seats_available(showing_id_param, num_seats_param, @is_available);
    SET is_available = @is_available;
    
    IF is_available = TRUE THEN
        -- Get ticket price
        SELECT price INTO ticket_price FROM showing WHERE id = showing_id_param;
        
        -- Calculate total price
        SET total_price_calculated = ticket_price * num_seats_param;
        
        -- Create booking
        INSERT INTO booking (user_id, showing_id, num_seats, booking_time, total_price, status, seat_numbers)
        VALUES (user_id_param, showing_id_param, num_seats_param, NOW(), total_price_calculated, 'active', seat_numbers_param);
        
        -- Get booking id
        SET booking_id = LAST_INSERT_ID();
        
        -- Commit transaction
        COMMIT;
    ELSE
        -- Rollback transaction
        ROLLBACK;
        SET booking_id = 0;
    END IF;
END //
DELIMITER ;

-- Cancel booking
DELIMITER //
CREATE PROCEDURE IF NOT EXISTS cancel_booking(
    IN booking_id_param INT,
    IN user_id_param INT,
    OUT success BOOLEAN
)
BEGIN
    DECLARE booking_count INT;
    DECLARE booking_status VARCHAR(20);
    
    -- Start transaction
    START TRANSACTION;
    
    -- Check if booking exists and belongs to user
    SELECT COUNT(*), status INTO booking_count, booking_status
    FROM booking
    WHERE id = booking_id_param AND user_id = user_id_param;
    
    IF booking_count > 0 AND booking_status = 'active' THEN
        -- Update booking status
        UPDATE booking SET status = 'cancelled' WHERE id = booking_id_param;
        
        -- Commit transaction
        COMMIT;
        SET success = TRUE;
    ELSE
        -- Rollback transaction
        ROLLBACK;
        SET success = FALSE;
    END IF;
END //
DELIMITER ;

-- VIEWS -------------------------------------------------------------

-- View for upcoming showings with movie and theater info
CREATE OR REPLACE VIEW upcoming_showings AS
SELECT 
    s.id,
    s.showing_time,
    s.price,
    s.available_seats,
    m.title AS movie_title,
    m.duration AS movie_duration,
    m.poster_url,
    t.name AS theater_name,
    t.capacity
FROM showing s
JOIN movie m ON s.movie_id = m.id
JOIN theater t ON s.theater_id = t.id
WHERE s.showing_time > NOW()
ORDER BY s.showing_time;

-- View for user bookings with movie and showing info
CREATE OR REPLACE VIEW user_bookings AS
SELECT 
    b.id,
    b.user_id,
    b.num_seats,
    b.booking_time,
    b.total_price,
    b.status,
    b.seat_numbers,
    m.title AS movie_title,
    m.poster_url,
    s.showing_time,
    t.name AS theater_name
FROM booking b
JOIN showing s ON b.showing_id = s.id
JOIN movie m ON s.movie_id = m.id
JOIN theater t ON s.theater_id = t.id
ORDER BY s.showing_time;

-- View for movie statistics (bookings, revenue)
CREATE OR REPLACE VIEW movie_statistics AS
SELECT 
    m.id,
    m.title,
    COUNT(DISTINCT s.id) AS showing_count,
    COUNT(DISTINCT b.id) AS booking_count,
    SUM(b.total_price) AS total_revenue
FROM movie m
LEFT JOIN showing s ON m.id = s.movie_id
LEFT JOIN booking b ON s.id = b.showing_id AND b.status = 'active'
GROUP BY m.id, m.title
ORDER BY total_revenue DESC;