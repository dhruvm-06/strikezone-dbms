USE strikezone_db;

-- 1. INNER JOIN: View all bookings with Customer Name and Lane details
SELECT b.Booking_ID, c.Full_Name AS Customer, l.Lane_Number, l.Lane_Type,
       b.Booking_Date, b.Start_Time, b.End_Time, b.Booking_Status
FROM BOOKING b
INNER JOIN CUSTOMER c ON b.Customer_ID = c.Customer_ID
INNER JOIN LANE l ON b.Lane_ID = l.Lane_ID
ORDER BY b.Booking_Date DESC;

-- 2. LEFT JOIN + GROUP BY + SUM/COUNT: Total bookings and revenue per lane
SELECT l.Lane_Number, l.Lane_Type,
       COUNT(DISTINCT b.Booking_ID) AS Total_Bookings,
       COALESCE(SUM(CASE WHEN p.Payment_Status = 'SUCCESS' THEN p.Amount ELSE 0 END), 0) AS Total_Revenue
FROM LANE l
LEFT JOIN BOOKING b ON l.Lane_ID = b.Lane_ID
LEFT JOIN PAYMENT p ON b.Booking_ID = p.Booking_ID
GROUP BY l.Lane_ID, l.Lane_Number, l.Lane_Type
ORDER BY Total_Revenue DESC;

-- 3. SUBQUERY (NOT EXISTS): Customers who registered but have never booked a lane
SELECT c.Customer_ID, c.Full_Name, c.Phone
FROM CUSTOMER c
WHERE NOT EXISTS (
    SELECT 1 FROM BOOKING b WHERE b.Customer_ID = c.Customer_ID
);

-- 4. MULTI-TABLE JOIN + AGGREGATION: Player stats (Games Played, High Score, Wins)
SELECT c.Full_Name AS Player,
       COUNT(g.Booking_ID) AS Games_Played,
       MAX(g.Final_Score) AS Highest_Score,
       SUM(g.Is_Winner) AS Total_Wins
FROM GAME_SCORE g
INNER JOIN CUSTOMER c ON g.Customer_ID = c.Customer_ID
GROUP BY c.Customer_ID, c.Full_Name
ORDER BY Highest_Score DESC;

-- 5. GROUP BY: Revenue breakdown by Payment Method (Successful payments only)
SELECT Payment_Method,
       COUNT(Payment_ID) AS Transactions,
       SUM(Amount) AS Total_Collected
FROM PAYMENT
WHERE Payment_Status = 'SUCCESS'
GROUP BY Payment_Method
ORDER BY Total_Collected DESC;