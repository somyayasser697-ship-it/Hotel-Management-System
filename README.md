
# Hotel Management System

Flask hotel administration application backed by Microsoft SQL Server through pyodbc and Windows Authentication.

## Start the application

Open PowerShell in `D:\HotelManagementSystem`. Use the existing virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
python app.py
```

Or run without activating it:

```powershell
.\venv\Scripts\python.exe app.py
```

Open the Dashboard at <http://127.0.0.1:5000>.

## Database connection

The connection helper is in `database.py`. It loads optional settings from `.env` using python-dotenv. The project defaults and example configuration are in `.env.example`:

- Server: `Somya`
- Database: `HotelManagementDB`
- Driver: `ODBC Driver 18 for SQL Server`
- Authentication: Windows integrated authentication
- Encryption: enabled; `TrustServerCertificate=yes` is intended for this local development setup

Application startup does **not** execute database initialization. `database.initialize()` exists as a separate helper but is not called by `app.py`. The SQL file is provided for inspection or an explicitly planned setup only; this README does not instruct running it against the existing database.

## Database tables

The approved database contains these eight tables:

- `CUSTOMER`
- `STAFF`
- `ROOM_TYPE`
- `ROOM`
- `RESERVATION`
- `RESERVATION_ROOM`
- `PAYMENT`
- `RECEIPT`

The reference SQL schema script is `database/create_database.sql`. Do not execute it against a populated database without first verifying its contents and obtaining appropriate approval.

## Application modules

The Dashboard displays database-driven totals and recent activity. Customers, Staff, Room Types, Rooms, Reservations, and Receipts have management pages. Payments are view-only in the generic Payments module; a full payment is recorded as part of creating a reservation. Reservation creation checks date availability, calculates the room total server-side, and saves the reservation, room assignments, and mandatory payment transactionally. Receipt issuance during that workflow is optional.

Templates are under `templates/`. `app.py` defines routes and application logic; `database.py` handles SQL Server connections and query execution.

## Troubleshooting

- Ensure the SQL Server service is running and the Windows account has access to `HotelManagementDB`.
- Confirm ODBC Driver 18 is installed.
- Check `.env` values if they override the documented defaults. Do not share that file because it may contain local secrets.
- Database connection/query errors appear in the application output or page warning.
