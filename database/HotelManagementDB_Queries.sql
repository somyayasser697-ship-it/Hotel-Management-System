
USE HotelManagementDB;
GO



SELECT COUNT(*) FROM CUSTOMER;
SELECT COUNT(*) FROM STAFF;
SELECT COUNT(*) FROM ROOM_TYPE;
SELECT COUNT(*) FROM ROOM;
SELECT COUNT(*) FROM RESERVATION;
SELECT COUNT(*) FROM PAYMENT;
SELECT COUNT(*) FROM RECEIPT;
SELECT COUNT(*) FROM RESERVATION_ROOM;


SELECT * FROM CUSTOMER;
SELECT * FROM STAFF;
SELECT * FROM ROOM_TYPE;
SELECT * FROM ROOM;
SELECT * FROM RESERVATION;
SELECT * FROM PAYMENT;
SELECT * FROM RECEIPT;




INSERT INTO CUSTOMER
(Customer_ID, Name, Email, Phone)
VALUES
(21, 'Test Customer', 'test@gmail.com', '01000000021');



INSERT INTO STAFF
(Staff_ID, Name, Phone, Email, Job_Title)
VALUES
(21, 'Test Staff', '01100000021',
 'teststaff@gmail.com', 'Receptionist');


INSERT INTO ROOM_TYPE
(Type_ID, Type_Name, Capacity, Price_Per_Night)
VALUES
(21, 'Test Room', 2, 1000);



-- Use a new Room_ID

INSERT INTO ROOM
(Room_ID, Room_Number, Room_Status, Type_ID)
VALUES
(21, '301', 'Available', 21);




SELECT * FROM CUSTOMER WHERE Customer_ID = 21;
SELECT * FROM STAFF WHERE Staff_ID = 21;
SELECT * FROM ROOM_TYPE WHERE Type_ID = 21;
SELECT * FROM ROOM WHERE Room_ID = 21;



SELECT Reservation_ID
FROM RESERVATION
WHERE Reservation_ID NOT IN
(
    SELECT Reservation_ID
    FROM PAYMENT
);




SELECT Reservation_ID, COUNT(*) AS PaymentCount
FROM PAYMENT
GROUP BY Reservation_ID
HAVING COUNT(*) > 1;




SELECT r.Reservation_ID, r.Total_Amount, p.Amount
FROM RESERVATION r
JOIN PAYMENT p
ON r.Reservation_ID = p.Reservation_ID
WHERE r.Total_Amount <> p.Amount;




SELECT p.Payment_ID, p.Amount, rc.Total_Amount
FROM PAYMENT p
JOIN RECEIPT rc
ON p.Payment_ID = rc.Payment_ID
WHERE p.Amount <> rc.Total_Amount;
