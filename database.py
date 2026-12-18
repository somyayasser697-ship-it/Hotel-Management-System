import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()

def connection(database=None):
    driver = os.getenv('DB_DRIVER', 'ODBC Driver 18 for SQL Server')
    server = os.getenv('DB_SERVER', 'Somya')
    name = database or os.getenv('DB_NAME', 'HotelManagementDB')
    trusted = os.getenv('DB_TRUSTED_CONNECTION', 'yes')
    encrypt = os.getenv('DB_ENCRYPT', 'yes')
    cert = os.getenv('DB_TRUST_SERVER_CERTIFICATE', 'yes')
    return pyodbc.connect(f'DRIVER={{{driver}}};SERVER={server};DATABASE={name};Trusted_Connection={trusted};Encrypt={encrypt};TrustServerCertificate={cert}', timeout=5)

def initialize():
    """Create database and missing approved tables, without dropping existing data."""
    from pathlib import Path
    script = Path(__file__).parent / 'database' / 'create_database.sql'
    batches = []
    current = []
    for line in script.read_text(encoding='utf-8').splitlines():
        if line.strip().upper() == 'GO':
            if current: batches.append('\n'.join(current)); current = []
        else: current.append(line)
    if current: batches.append('\n'.join(current))
    database = os.getenv('DB_NAME', 'HotelManagementDB')
    try:
        # CREATE DATABASE is forbidden inside an implicit or explicit transaction.
        master = pyodbc.connect(
            f"DRIVER={{{os.getenv('DB_DRIVER', 'ODBC Driver 18 for SQL Server')}}};"
            f"SERVER={os.getenv('DB_SERVER', 'Somya')};DATABASE=master;"
            f"Trusted_Connection={os.getenv('DB_TRUSTED_CONNECTION', 'yes')};"
            f"Encrypt={os.getenv('DB_ENCRYPT', 'yes')};"
            f"TrustServerCertificate={os.getenv('DB_TRUST_SERVER_CERTIFICATE', 'yes')};",
            timeout=5, autocommit=True)
        try:
            cursor = master.cursor()
            cursor.execute('SELECT DB_ID(?)', database)
            if cursor.fetchone()[0] is None:
                # Database identifier is configured locally; quote it as a SQL identifier.
                safe_name = database.replace(']', ']]')
                cursor.execute(f'CREATE DATABASE [{safe_name}]')
        finally:
            master.close()

        # Table DDL runs only after connecting directly to the ensured database.
        with connection(database) as conn:
            cursor = conn.cursor()
            for batch in batches:
                cursor.execute(batch)
            cursor.execute("IF NOT EXISTS (SELECT 1 FROM dbo.ROOM_TYPE WHERE Type_Name='Single') INSERT dbo.ROOM_TYPE (Type_ID,Type_Name,Capacity,Price_Per_Night) SELECT ISNULL(MAX(Type_ID),0)+1,'Single',1,0 FROM dbo.ROOM_TYPE")
            cursor.execute("IF NOT EXISTS (SELECT 1 FROM dbo.ROOM_TYPE WHERE Type_Name='Double') INSERT dbo.ROOM_TYPE (Type_ID,Type_Name,Capacity,Price_Per_Night) SELECT ISNULL(MAX(Type_ID),0)+1,'Double',2,0 FROM dbo.ROOM_TYPE")
            cursor.execute("IF NOT EXISTS (SELECT 1 FROM dbo.ROOM_TYPE WHERE Type_Name='Triple') INSERT dbo.ROOM_TYPE (Type_ID,Type_Name,Capacity,Price_Per_Night) SELECT ISNULL(MAX(Type_ID),0)+1,'Triple',3,0 FROM dbo.ROOM_TYPE")
            conn.commit()
    except Exception as exc:
        raise RuntimeError(f"Database initialization failed: {exc}") from exc

def query(sql, params=()):
    with connection() as conn:
        cur = conn.cursor()
        cur.execute(sql, params)
        if cur.description:
            columns = [c[0] for c in cur.description]
            return [dict(zip(columns, row)) for row in cur.fetchall()]
        conn.commit()
        return []
