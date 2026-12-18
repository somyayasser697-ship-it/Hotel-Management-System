SELECT COUNT(*) AS CustomerCount FROM dbo.CUSTOMER;
SELECT COUNT(*) AS PaymentCount FROM dbo.PAYMENT;
SELECT COUNT(*) AS ReceiptCount FROM dbo.RECEIPT;
SELECT COUNT(*) AS ReservationCount FROM dbo.RESERVATION;
SELECT COUNT(*) AS ReservationRoomCount FROM dbo.RESERVATION_ROOM;
SELECT COUNT(*) AS RoomCount FROM dbo.ROOM;
SELECT COUNT(*) AS RoomTypeCount FROM dbo.ROOM_TYPE;
SELECT COUNT(*) AS StaffCount FROM dbo.STAFF;

SELECT COUNT(*) AS ReservationRoomCount
FROM dbo.RESERVATION_ROOM;


SELECT
    TABLE_NAME,
    COLUMN_NAME,
    COLUMNPROPERTY(
        OBJECT_ID(QUOTENAME(TABLE_SCHEMA) + '.' + QUOTENAME(TABLE_NAME)),
        COLUMN_NAME,
        'IsIdentity'
    ) AS IsIdentity
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'dbo'
  AND COLUMN_NAME IN (
      'Customer_ID', 'Payment_ID', 'Receipt_ID',
      'Reservation_ID', 'Staff_ID', 'Type_ID', 'Room_ID'
  )
ORDER BY TABLE_NAME;


SELECT Customer_ID, Name
FROM dbo.CUSTOMER;

SELECT Type_ID, Type_Name
FROM dbo.ROOM_TYPE;



EXEC sp_help 'dbo.CUSTOMER';
EXEC sp_help 'dbo.STAFF';
EXEC sp_help 'dbo.ROOM_TYPE';
EXEC sp_help 'dbo.ROOM';
EXEC sp_help 'dbo.RESERVATION';
EXEC sp_help 'dbo.RESERVATION_ROOM';
EXEC sp_help 'dbo.PAYMENT';
EXEC sp_help 'dbo.RECEIPT';



USE [HotelManagementDB];
GO

BEGIN TRY
    BEGIN TRANSACTION;

    -- 1. Add 19 Customers (Customer 1 already exists)
    INSERT INTO dbo.CUSTOMER
        (Customer_ID, Name, Email, Phone)
    VALUES
    (2, 'Ahmed Ali', 'ahmed@gmail.com', '01010000002'),
    (3, 'Mona Hassan', 'mona@gmail.com', '01010000003'),
    (4, 'Omar Khaled', 'omar@gmail.com', '01010000004'),
    (5, 'Sara Mohamed', 'sara@gmail.com', '01010000005'),
    (6, 'Youssef Adel', 'youssef@gmail.com', '01010000006'),
    (7, 'Nour Ahmed', 'nour@gmail.com', '01010000007'),
    (8, 'Ali Mahmoud', 'ali@gmail.com', '01010000008'),
    (9, 'Salma Mostafa', 'salma@gmail.com', '01010000009'),
    (10, 'Karim Samir', 'karim@gmail.com', '01010000010'),
    (11, 'Hana Tarek', 'hana@gmail.com', '01010000011'),
    (12, 'Amr Nabil', 'amr@gmail.com', '01010000012'),
    (13, 'Laila Hany', 'laila@gmail.com', '01010000013'),
    (14, 'Ziad Ashraf', 'ziad@gmail.com', '01010000014'),
    (15, 'Farah Mostafa', 'farah@gmail.com', '01010000015'),
    (16, 'Malak Sherif', 'malak@gmail.com', '01010000016'),
    (17, 'Hassan Fathy', 'hassan@gmail.com', '01010000017'),
    (18, 'Nada Sameh', 'nada@gmail.com', '01010000018'),
    (19, 'Adam Wael', 'adam@gmail.com', '01010000019'),
    (20, 'Yara Hossam', 'yara@gmail.com', '01010000020');

    -- 2. Add 20 Staff Members
    INSERT INTO dbo.STAFF
        (Staff_ID, Name, Phone, Email, Job_Title)
    VALUES
    (1, 'Mohamed Adel', '01110000001', 'staff1@gmail.com', 'Manager'),
    (2, 'Ahmed Samir', '01110000002', 'staff2@gmail.com', 'Receptionist'),
    (3, 'Sara Ali', '01110000003', 'staff3@gmail.com', 'Accountant'),
    (4, 'Mona Hassan', '01110000004', 'staff4@gmail.com', 'Receptionist'),
    (5, 'Omar Nabil', '01110000005', 'staff5@gmail.com', 'Supervisor'),
    (6, 'Nour Tarek', '01110000006', 'staff6@gmail.com', 'Accountant'),
    (7, 'Ali Mostafa', '01110000007', 'staff7@gmail.com', 'Receptionist'),
    (8, 'Hana Mahmoud', '01110000008', 'staff8@gmail.com', 'Manager'),
    (9, 'Karim Adel', '01110000009', 'staff9@gmail.com', 'Supervisor'),
    (10, 'Salma Ashraf', '01110000010', 'staff10@gmail.com', 'Receptionist'),
    (11, 'Youssef Hany', '01110000011', 'staff11@gmail.com', 'Accountant'),
    (12, 'Farah Samir', '01110000012', 'staff12@gmail.com', 'Receptionist'),
    (13, 'Amr Khaled', '01110000013', 'staff13@gmail.com', 'Supervisor'),
    (14, 'Laila Nabil', '01110000014', 'staff14@gmail.com', 'Manager'),
    (15, 'Ziad Fathy', '01110000015', 'staff15@gmail.com', 'Receptionist'),
    (16, 'Nada Wael', '01110000016', 'staff16@gmail.com', 'Accountant'),
    (17, 'Adam Sherif', '01110000017', 'staff17@gmail.com', 'Supervisor'),
    (18, 'Malak Hossam', '01110000018', 'staff18@gmail.com', 'Receptionist'),
    (19, 'Hassan Sameh', '01110000019', 'staff19@gmail.com', 'Accountant'),
    (20, 'Yara Ibrahim', '01110000020', 'staff20@gmail.com', 'Receptionist');

    -- 3. Add 17 Room Types (Types 1, 2, 3 already exist)
    INSERT INTO dbo.ROOM_TYPE
        (Type_ID, Type_Name, Capacity, Price_Per_Night)
    VALUES
    (4, 'Family', 4, 1500),
    (5, 'Deluxe', 2, 1800),
    (6, 'Suite', 3, 2500),
    (7, 'Executive', 2, 2200),
    (8, 'Luxury', 2, 3000),
    (9, 'Presidential', 5, 5000),
    (10, 'Twin', 2, 1200),
    (11, 'King', 2, 1600),
    (12, 'Queen', 2, 1400),
    (13, 'Studio', 2, 1100),
    (14, 'Garden View', 2, 1700),
    (15, 'Sea View', 2, 2000),
    (16, 'Connecting', 4, 2800),
    (17, 'Junior Suite', 3, 2300),
    (18, 'Honeymoon', 2, 3200),
    (19, 'Accessible', 2, 1300),
    (20, 'Penthouse', 4, 4500);

    -- 4. Add 20 Rooms
    INSERT INTO dbo.ROOM
        (Room_ID, Room_Number, Room_Status, Type_ID)
    VALUES
    (1, '101', 'Available', 1),
    (2, '102', 'Available', 2),
    (3, '103', 'Available', 3),
    (4, '104', 'Available', 4),
    (5, '105', 'Available', 5),
    (6, '106', 'Available', 6),
    (7, '107', 'Available', 7),
    (8, '108', 'Available', 8),
    (9, '109', 'Available', 9),
    (10, '110', 'Available', 10),
    (11, '201', 'Available', 11),
    (12, '202', 'Available', 12),
    (13, '203', 'Available', 13),
    (14, '204', 'Available', 14),
    (15, '205', 'Available', 15),
    (16, '206', 'Available', 16),
    (17, '207', 'Available', 17),
    (18, '208', 'Available', 18),
    (19, '209', 'Available', 19),
    (20, '210', 'Available', 20);

    COMMIT TRANSACTION;
    PRINT 'Stage 1 completed successfully.';

END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    SELECT ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO

-- Verify the four tables
SELECT 'CUSTOMER' AS TableName, COUNT(*) AS TotalRows FROM dbo.CUSTOMER
UNION ALL SELECT 'STAFF', COUNT(*) FROM dbo.STAFF
UNION ALL SELECT 'ROOM_TYPE', COUNT(*) FROM dbo.ROOM_TYPE
UNION ALL SELECT 'ROOM', COUNT(*) FROM dbo.ROOM;



USE HotelManagementDB;
GO

SELECT r.Reservation_ID
FROM dbo.RESERVATION r
LEFT JOIN dbo.PAYMENT p
    ON r.Reservation_ID = p.Reservation_ID
WHERE p.Payment_ID IS NULL;


SELECT Reservation_ID, COUNT(*) AS PaymentCount
FROM dbo.PAYMENT
GROUP BY Reservation_ID
HAVING COUNT(*) > 1;


SELECT
    r.Reservation_ID,
    r.Total_Amount,
    p.Amount AS Payment_Amount
FROM dbo.RESERVATION r
JOIN dbo.PAYMENT p
    ON r.Reservation_ID = p.Reservation_ID
WHERE r.Total_Amount <> p.Amount;


SELECT
    p.Payment_ID,
    p.Amount,
    rc.Total_Amount AS Receipt_Amount
FROM dbo.PAYMENT p
JOIN dbo.RECEIPT rc
    ON p.Payment_ID = rc.Payment_ID
WHERE p.Amount <> rc.Total_Amount;