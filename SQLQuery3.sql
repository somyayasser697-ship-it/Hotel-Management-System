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





USE HotelManagementDB;

SELECT
    COUNT(*) AS TotalRooms,
    SUM(CASE
        WHEN Room_Status = 'Available' THEN 1
        ELSE 0
    END) AS RoomsMarkedAvailable
FROM dbo.ROOM;

SELECT
    rr.Room_ID,
    rm.Room_Number,
    r.Reservation_ID,
    r.Check_In_Date,
    r.Check_Out_Date
FROM dbo.RESERVATION_ROOM rr
JOIN dbo.ROOM rm
    ON rr.Room_ID = rm.Room_ID
JOIN dbo.RESERVATION r
    ON rr.Reservation_ID = r.Reservation_ID
WHERE
    r.Check_In_Date <= CAST(GETDATE() AS DATE)
    AND r.Check_Out_Date > CAST(GETDATE() AS DATE)
ORDER BY rr.Room_ID;



USE HotelManagementDB;

SELECT
    r.Reservation_ID,
    r.Total_Amount,
    rr.Room_ID,
    rm.Room_Number,
    p.Payment_ID,
    p.Amount AS Payment_Amount,
    p.Payment_Status,
    p.Payment_Method
FROM dbo.RESERVATION r
JOIN dbo.RESERVATION_ROOM rr
    ON r.Reservation_ID = rr.Reservation_ID
JOIN dbo.ROOM rm
    ON rr.Room_ID = rm.Room_ID
JOIN dbo.PAYMENT p
    ON r.Reservation_ID = p.Reservation_ID
WHERE r.Reservation_ID = 3;



SELECT
    Receipt_ID,
    Total_Amount,
    Issue_Date,
    Payment_ID
FROM dbo.RECEIPT
ORDER BY Receipt_ID;


USE HotelManagementDB;
GO

SELECT
    TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;


USE [Hotel ManagementDB];
GO

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    DATA_TYPE,
    CHARACTER_MAXIMUM_LENGTH,
    NUMERIC_PRECISION,
    NUMERIC_SCALE,
    IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'dbo'
ORDER BY TABLE_NAME, ORDINAL_POSITION;


USE [Hotel ManagementDB];
GO

SELECT
    TC.CONSTRAINT_NAME,
    TC.CONSTRAINT_TYPE,
    KCU.TABLE_NAME,
    KCU.COLUMN_NAME,
    KCU.ORDINAL_POSITION,
    RC.UNIQUE_CONSTRAINT_NAME,
    KCU2.TABLE_NAME AS REFERENCED_TABLE,
    KCU2.COLUMN_NAME AS REFERENCED_COLUMN
FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS AS TC
INNER JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE AS KCU
    ON TC.CONSTRAINT_NAME = KCU.CONSTRAINT_NAME
    AND TC.TABLE_SCHEMA = KCU.TABLE_SCHEMA
LEFT JOIN INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS AS RC
    ON TC.CONSTRAINT_NAME = RC.CONSTRAINT_NAME
LEFT JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE AS KCU2
    ON RC.UNIQUE_CONSTRAINT_NAME = KCU2.CONSTRAINT_NAME
    AND KCU.ORDINAL_POSITION = KCU2.ORDINAL_POSITION
WHERE TC.TABLE_SCHEMA = 'dbo'
    AND TC.CONSTRAINT_TYPE IN ('PRIMARY KEY', 'FOREIGN KEY')
ORDER BY
    KCU.TABLE_NAME,
    TC.CONSTRAINT_TYPE,
    KCU.ORDINAL_POSITION;

    SELECT
    name AS DatabaseName,
    database_id
FROM sys.databases
ORDER BY name;


USE [HotelManagementDB];
GO

SELECT
    TC.CONSTRAINT_NAME,
    TC.CONSTRAINT_TYPE,
    KCU.TABLE_NAME,
    KCU.COLUMN_NAME,
    KCU.ORDINAL_POSITION,
    RC.UNIQUE_CONSTRAINT_NAME,
    KCU2.TABLE_NAME AS REFERENCED_TABLE,
    KCU2.COLUMN_NAME AS REFERENCED_COLUMN
FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS AS TC
INNER JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE AS KCU
    ON TC.CONSTRAINT_NAME = KCU.CONSTRAINT_NAME
    AND TC.TABLE_SCHEMA = KCU.TABLE_SCHEMA
LEFT JOIN INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS AS RC
    ON TC.CONSTRAINT_NAME = RC.CONSTRAINT_NAME
LEFT JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE AS KCU2
    ON RC.UNIQUE_CONSTRAINT_NAME = KCU2.CONSTRAINT_NAME
    AND KCU.ORDINAL_POSITION = KCU2.ORDINAL_POSITION
WHERE TC.TABLE_SCHEMA = 'dbo'
    AND TC.CONSTRAINT_TYPE IN ('PRIMARY KEY', 'FOREIGN KEY')
ORDER BY
    KCU.TABLE_NAME,
    TC.CONSTRAINT_TYPE,
    KCU.ORDINAL_POSITION;




    USE [HotelManagementDB];
GO

SELECT
    t.name AS TableName,
    o.name AS ConstraintName,
    CASE o.type
        WHEN 'UQ' THEN 'UNIQUE'
        WHEN 'C'  THEN 'CHECK'
        WHEN 'D'  THEN 'DEFAULT'
    END AS ConstraintType,
    COALESCE(cc.definition, dc.definition) AS ConstraintDefinition
FROM sys.objects o
INNER JOIN sys.tables t
    ON o.parent_object_id = t.object_id
LEFT JOIN sys.check_constraints cc
    ON o.object_id = cc.object_id
LEFT JOIN sys.default_constraints dc
    ON o.object_id = dc.object_id
WHERE o.type IN ('UQ', 'C', 'D')
  AND SCHEMA_NAME(t.schema_id) = 'dbo'
ORDER BY t.name, ConstraintType;




USE [HotelManagementDB];
GO

SELECT
    t.name AS TableName,
    i.name AS ConstraintName,
    c.name AS ColumnName,
    i.is_unique,
    i.is_primary_key
FROM sys.indexes i
INNER JOIN sys.tables t
    ON i.object_id = t.object_id
INNER JOIN sys.index_columns ic
    ON i.object_id = ic.object_id
    AND i.index_id = ic.index_id
INNER JOIN sys.columns c
    ON ic.object_id = c.object_id
    AND ic.column_id = c.column_id
WHERE i.is_unique = 1
  AND i.is_primary_key = 0
  AND t.name <> 'sysdiagrams'
ORDER BY t.name, i.name, ic.key_ordinal;


USE [HotelManagementDB];
GO

SELECT
    name AS ForeignKeyName,
    OBJECT_NAME(parent_object_id) AS TableName,
    is_disabled,
    is_not_trusted
FROM sys.foreign_keys
ORDER BY TableName;

DBCC CHECKCONSTRAINTS WITH ALL_CONSTRAINTS;

USE [HotelManagementDB];
GO

-- 1. Reservations without payment
SELECT
    R.Reservation_ID,
    R.Total_Amount
FROM RESERVATION R
LEFT JOIN PAYMENT P
    ON R.Reservation_ID = P.Reservation_ID
WHERE P.Payment_ID IS NULL;

-- 2. Reservations with more than one payment
SELECT
    Reservation_ID,
    COUNT(*) AS PaymentCount
FROM PAYMENT
WHERE Reservation_ID IS NOT NULL
GROUP BY Reservation_ID
HAVING COUNT(*) > 1;

-- 3. Reservation amount versus payment amount
SELECT
    R.Reservation_ID,
    R.Total_Amount AS ReservationAmount,
    P.Amount AS PaymentAmount
FROM RESERVATION R
INNER JOIN PAYMENT P
    ON R.Reservation_ID = P.Reservation_ID
WHERE R.Total_Amount IS NULL
   OR P.Amount IS NULL
   OR R.Total_Amount <> P.Amount;

-- 4. Receipt amount versus payment amount
SELECT
    RC.Receipt_ID,
    RC.Payment_ID,
    RC.Total_Amount AS ReceiptAmount,
    P.Amount AS PaymentAmount
FROM RECEIPT RC
INNER JOIN PAYMENT P
    ON RC.Payment_ID = P.Payment_ID
WHERE RC.Total_Amount IS NULL
   OR P.Amount IS NULL
   OR RC.Total_Amount <> P.Amount;

-- 5. Invalid reservation dates
SELECT
    Reservation_ID,
    Check_In_Date,
    Check_Out_Date
FROM RESERVATION
WHERE Check_In_Date IS NULL
   OR Check_Out_Date IS NULL
   OR Check_Out_Date <= Check_In_Date;


   USE [HotelManagementDB];
GO

-- Reservation #1 details
SELECT
    R.Reservation_ID,
    R.Booking_Date,
    R.Check_In_Date,
    R.Check_Out_Date,
    R.Total_Amount AS Reservation_Total,
    P.Payment_ID,
    P.Amount AS Payment_Amount,
    P.Payment_Method,
    P.Payment_Status,
    RC.Receipt_ID,
    RC.Total_Amount AS Receipt_Amount
FROM RESERVATION R
LEFT JOIN PAYMENT P
    ON R.Reservation_ID = P.Reservation_ID
LEFT JOIN RECEIPT RC
    ON P.Payment_ID = RC.Payment_ID
WHERE R.Reservation_ID = 1;

-- Rooms assigned to Reservation #1
SELECT
    RR.Reservation_ID,
    RM.Room_ID,
    RM.Room_Number,
    RT.Type_Name,
    RT.Price_Per_Night,
    R.Check_In_Date,
    R.Check_Out_Date,
    DATEDIFF(DAY, R.Check_In_Date, R.Check_Out_Date) AS Nights
FROM RESERVATION_ROOM RR
INNER JOIN ROOM RM
    ON RR.Room_ID = RM.Room_ID
INNER JOIN ROOM_TYPE RT
    ON RM.Type_ID = RT.Type_ID
INNER JOIN RESERVATION R
    ON RR.Reservation_ID = R.Reservation_ID
WHERE RR.Reservation_ID = 1;


USE [HotelManagementDB];
GO

SELECT
    R.Reservation_ID,
    R.Booking_Date,
    R.Check_In_Date,
    R.Check_Out_Date,
    R.Total_Amount,
    SUM(
        RT.Price_Per_Night *
        DATEDIFF(DAY, R.Check_In_Date, R.Check_Out_Date)
    ) AS Calculated_Total,
    COUNT(RR.Room_ID) AS Assigned_Rooms,
    P.Amount AS Payment_Amount,
    P.Payment_Status,
    RC.Total_Amount AS Receipt_Amount
FROM RESERVATION R
LEFT JOIN RESERVATION_ROOM RR
    ON R.Reservation_ID = RR.Reservation_ID
LEFT JOIN ROOM RM
    ON RR.Room_ID = RM.Room_ID
LEFT JOIN ROOM_TYPE RT
    ON RM.Type_ID = RT.Type_ID
LEFT JOIN PAYMENT P
    ON R.Reservation_ID = P.Reservation_ID
LEFT JOIN RECEIPT RC
    ON P.Payment_ID = RC.Payment_ID
GROUP BY
    R.Reservation_ID,
    R.Booking_Date,
    R.Check_In_Date,
    R.Check_Out_Date,
    R.Total_Amount,
    P.Amount,
    P.Payment_Status,
    RC.Total_Amount
ORDER BY R.Reservation_ID;