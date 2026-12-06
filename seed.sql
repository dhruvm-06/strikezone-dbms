USE strikezone_db;

INSERT INTO CUSTOMER (Full_Name, Phone, Email) VALUES
('Aarav Sharma', '9876543210', 'aarav.sharma@example.com'),
('Diya Nair', '9876543211', 'diya.nair@example.com'),
('Rohan Verma', '9876543212', 'rohan.verma@example.com'),
('Sneha Kulkarni', '9876543213', 'sneha.k@example.com'),
('Karthik Rao', '9876543214', 'karthik.rao@example.com'),
('Meera Iyer', '9876543215', 'meera.iyer@example.com'),
('Vikram Joshi', '9876543216', 'vikram.j@example.com'),
('Ananya Menon', '9876543217', 'ananya.m@example.com'),
('Siddharth Gowda', '9876543218', 'siddharth.g@example.com'),
('Pooja Hegde', '9876543219', 'pooja.h@example.com'),
('Nikhil Bhat', '9876543220', 'nikhil.bhat@example.com'),
('Kavya Shetty', '9876543221', 'kavya.shetty@example.com');

INSERT INTO LANE (Lane_Number, Lane_Type, Hourly_Rate, Operational_Status) VALUES
(1, 'STANDARD', 500.00, 'ACTIVE'),
(2, 'STANDARD', 500.00, 'ACTIVE'),
(3, 'STANDARD', 500.00, 'ACTIVE'),
(4, 'STANDARD', 500.00, 'ACTIVE'),
(5, 'BUMPER_KIDS', 450.00, 'ACTIVE'),
(6, 'BUMPER_KIDS', 450.00, 'ACTIVE'),
(7, 'VIP', 900.00, 'ACTIVE'),
(8, 'VIP', 900.00, 'ACTIVE'),
(9, 'STANDARD', 500.00, 'MAINTENANCE'),
(10, 'VIP', 900.00, 'ACTIVE');

INSERT INTO BOOKING (Customer_ID, Lane_ID, Booking_Date, Start_Time, End_Time, Player_Count, Booking_Status) VALUES
(1, 1, '2026-12-01', '16:00:00', '17:00:00', 2, 'COMPLETED'),
(2, 2, '2026-12-01', '17:00:00', '18:00:00', 3, 'COMPLETED'),
(3, 7, '2026-12-02', '18:00:00', '19:30:00', 4, 'COMPLETED'),
(4, 3, '2026-12-03', '15:00:00', '16:00:00', 2, 'COMPLETED'),
(5, 5, '2026-12-04', '14:00:00', '15:00:00', 2, 'COMPLETED'),
(6, 8, '2026-12-05', '19:00:00', '20:00:00', 3, 'COMPLETED'),
(7, 4, '2026-12-06', '16:00:00', '17:00:00', 2, 'CONFIRMED'),
(8, 10, '2026-12-06', '18:00:00', '19:00:00', 4, 'CONFIRMED'),
(9, 1, '2026-12-07', '17:00:00', '18:00:00', 2, 'PENDING'),
(10, 2, '2026-12-07', '19:00:00', '20:00:00', 3, 'CANCELLED');

INSERT INTO PAYMENT (Booking_ID, Amount, Payment_Method, Payment_Status) VALUES
(1, 500.00, 'UPI', 'SUCCESS'),
(2, 500.00, 'CARD', 'SUCCESS'),
(3, 1350.00, 'CARD', 'SUCCESS'),
(4, 500.00, 'CASH', 'SUCCESS'),
(5, 450.00, 'UPI', 'SUCCESS'),
(6, 900.00, 'UPI', 'SUCCESS'),
(7, 500.00, 'UPI', 'SUCCESS'),
(8, 900.00, 'CARD', 'SUCCESS'),
(9, 500.00, 'UPI', 'PENDING'),
(10, 500.00, 'CARD', 'REFUNDED');

INSERT INTO GAME_SCORE (Booking_ID, Customer_ID, Final_Score, Is_Winner) VALUES
(1, 1, 185, TRUE),
(1, 2, 142, FALSE),
(2, 2, 160, FALSE),
(2, 3, 210, TRUE),
(3, 3, 195, TRUE),
(3, 4, 170, FALSE),
(4, 4, 155, TRUE),
(4, 5, 130, FALSE),
(5, 5, 120, TRUE),
(5, 6, 115, FALSE),
(6, 6, 225, TRUE),
(6, 7, 190, FALSE);