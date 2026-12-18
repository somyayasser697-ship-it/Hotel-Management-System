USE HotelManagementDB;
GO

SELECT
    r.Reservation_ID,
    r.Total_Amount AS Reservation_Total,
    p.Amount AS Payment_Amount,
    rc.Total_Amount AS Receipt_Amount,
    CASE
        WHEN r.Total_Amount = p.Amount
         AND p.Amount = rc.Total_Amount
        THEN 'ALL MATCH'
        ELSE 'MISMATCH'
    END AS Integrity_Result
FROM RESERVATION r
JOIN PAYMENT p ON r.Reservation_ID = p.Reservation_ID
JOIN RECEIPT rc ON p.Payment_ID = rc.Payment_ID
WHERE r.Reservation_ID = 1;