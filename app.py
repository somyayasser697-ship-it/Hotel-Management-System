import os
from flask import Flask, render_template, request, redirect, url_for, flash, abort
from database import query, connection

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'local-development-key')

MODULES = {
 'customers': ('Customers','CUSTOMER',['Name','Email','Phone']),
 'staff': ('Staff','STAFF',['Name','Phone','Email','Job_Title']),
 'room-types': ('Room Types','ROOM_TYPE',['Type_Name','Capacity','Price_Per_Night']),
 'rooms': ('Rooms','ROOM',['Room_Number','Room_Status','Type_ID']),
 'reservations': ('Reservations','RESERVATION',['Booking_Date','Check_In_Date','Check_Out_Date','Total_Amount','Customer_ID','Staff_ID']),
 'payments': ('Payments','PAYMENT',['Payment_Date','Amount','Payment_Method','Payment_Status','Reservation_ID']),
 'receipts': ('Receipts','RECEIPT',['Total_Amount','Issue_Date','Payment_ID'])}
PKEYS = {'customers':'Customer_ID','staff':'Staff_ID','room-types':'Type_ID','rooms':'Room_ID','reservations':'Reservation_ID','payments':'Payment_ID','receipts':'Receipt_ID'}

def choices_for(module):
    mapping={'Customer_ID':('CUSTOMER','Customer_ID','Name'),'Staff_ID':('STAFF','Staff_ID','Name'),'Type_ID':('ROOM_TYPE','Type_ID','Type_Name'),'Reservation_ID':('RESERVATION','Reservation_ID','Reservation_ID'),'Payment_ID':('PAYMENT','Payment_ID','Payment_ID'),'Room_ID':('ROOM','Room_ID','Room_Number')}
    needed=set(MODULES[module][2])
    if module=='reservations': needed.add('Room_ID')
    result = {}
    for field,(table,key,label) in mapping.items():
        if field not in needed: continue
        records = rows(f'SELECT {key} AS id, CAST({label} AS VARCHAR(100)) AS label FROM dbo.{table} ORDER BY {key}')
        result[field] = [(record['id'], record['label']) for record in records]
    return result

def rows(sql, params=()): return query(sql, params)

def reservation_form(error=None):
    ci=request.args.get('check_in',''); co=request.args.get('check_out','')
    customers=rows('SELECT Customer_ID AS id, Name AS label, Phone, Email FROM dbo.CUSTOMER ORDER BY Name')
    staff=rows('SELECT Staff_ID AS id, Name AS label FROM dbo.STAFF ORDER BY Name')
    rooms=[]
    valid_dates=False
    if ci and co:
        from datetime import date
        try:
            valid_dates=date.fromisoformat(co)>date.fromisoformat(ci)
        except ValueError: pass
    if valid_dates:
        rooms=rows("SELECT r.Room_ID, r.Room_Number, r.Room_Status, t.Type_Name, t.Capacity, t.Price_Per_Night FROM dbo.ROOM r JOIN dbo.ROOM_TYPE t ON t.Type_ID=r.Type_ID WHERE r.Room_Status='Available' AND NOT EXISTS (SELECT 1 FROM dbo.RESERVATION_ROOM rr JOIN dbo.RESERVATION b ON b.Reservation_ID=rr.Reservation_ID WHERE rr.Room_ID=r.Room_ID AND b.Check_In_Date < ? AND b.Check_Out_Date > ?) ORDER BY r.Room_Number",(co,ci))
    return render_template('reservation_form.html',customers=customers,staff=staff,rooms=rooms,check_in=ci,check_out=co,valid_dates=valid_dates,error=error)

@app.route('/reservations/new', methods=['GET'])
def reservation_new():
    try: return reservation_form()
    except Exception as exc: return reservation_form(f'Could not load reservation form: {exc}')

@app.route('/reservations/create', methods=['POST'])
def reservation_create():
    from datetime import date
    from decimal import Decimal, InvalidOperation
    conn=None
    try:
        ci=date.fromisoformat(request.form.get('Check_In_Date','')); co=date.fromisoformat(request.form.get('Check_Out_Date',''))
        if co<=ci: raise ValueError('Check-out must be after check-in.')
        staff_id=int(request.form.get('Staff_ID',''))
        room_ids=list(dict.fromkeys(int(x) for x in request.form.getlist('Room_ID')))
        if not room_ids or any(room_id<=0 for room_id in room_ids): raise ValueError('Select one or more valid rooms.')
        booking_raw=request.form.get('Booking_Date','').strip()
        try: booking_date=date.fromisoformat(booking_raw) if booking_raw else date.today()
        except ValueError: raise ValueError('Enter a valid booking date.')
        customer_id=request.form.get('Customer_ID','').strip()
        new_name=request.form.get('New_Name','').strip()
        with connection() as conn:
            cur=conn.cursor()
            # Serialize allocation of manual integer keys and room availability checks.
            cur.execute('SET TRANSACTION ISOLATION LEVEL SERIALIZABLE')
            cur.execute('SELECT Staff_ID FROM dbo.STAFF WHERE Staff_ID=?',staff_id)
            if not cur.fetchone(): raise ValueError('Select an existing staff member.')
            if new_name:
                phone=request.form.get('New_Phone','').strip() or None
                email=request.form.get('New_Email','').strip() or None
                cur.execute('SELECT Customer_ID FROM dbo.CUSTOMER WITH (UPDLOCK,HOLDLOCK) WHERE Name=? AND ((Phone=? ) OR (Phone IS NULL AND ? IS NULL)) AND ((Email=?) OR (Email IS NULL AND ? IS NULL))',new_name,phone,phone,email,email)
                match=cur.fetchone()
                if match: customer_id=match[0]
                else:
                    cur.execute('SELECT ISNULL(MAX(Customer_ID),0)+1 FROM dbo.CUSTOMER WITH (UPDLOCK,HOLDLOCK)'); customer_id=cur.fetchone()[0]
                    cur.execute('INSERT dbo.CUSTOMER (Customer_ID,Name,Email,Phone) VALUES (?,?,?,?)',customer_id,new_name,email,phone)
            else:
                try: customer_id=int(customer_id)
                except ValueError: raise ValueError('Choose a customer or enter details for a new customer.')
                cur.execute('SELECT Customer_ID FROM dbo.CUSTOMER WHERE Customer_ID=?',customer_id)
                if not cur.fetchone(): raise ValueError('Select an existing customer.')
            placeholders=','.join('?' for _ in room_ids)
            cur.execute(f"SELECT r.Room_ID,t.Price_Per_Night FROM dbo.ROOM r JOIN dbo.ROOM_TYPE t ON t.Type_ID=r.Type_ID WHERE r.Room_Status='Available' AND r.Room_ID IN ({placeholders}) AND NOT EXISTS (SELECT 1 FROM dbo.RESERVATION_ROOM rr JOIN dbo.RESERVATION b ON b.Reservation_ID=rr.Reservation_ID WHERE rr.Room_ID=r.Room_ID AND b.Check_In_Date < ? AND b.Check_Out_Date > ?)",room_ids+[co,ci])
            priced=cur.fetchall()
            if len(priced)!=len(room_ids): raise ValueError('One or more selected rooms are no longer available for those dates.')
            nights=(co-ci).days
            total=(sum((Decimal(str(row[1])) for row in priced),Decimal('0.00'))*nights).quantize(Decimal('0.01'))
            cur.execute('SELECT ISNULL(MAX(Reservation_ID),0)+1 FROM dbo.RESERVATION WITH (UPDLOCK,HOLDLOCK)'); rid=cur.fetchone()[0]
            cur.execute('INSERT dbo.RESERVATION (Reservation_ID,Booking_Date,Check_In_Date,Check_Out_Date,Total_Amount,Customer_ID,Staff_ID) VALUES (?,?,?,?,?,?,?)',rid,booking_date,ci,co,total,customer_id,staff_id)
            for room_id in room_ids: cur.execute('INSERT dbo.RESERVATION_ROOM (Reservation_ID,Room_ID) VALUES (?,?)',rid,room_id)
            payment_amount=request.form.get('Payment_Amount','').strip()
            if request.form.get('Create_Receipt')=='yes' and not payment_amount:
                raise ValueError('Enter payment details before issuing a receipt.')
            try:
                amount=Decimal(payment_amount)
                payment_date_raw=request.form.get('Payment_Date','').strip()
                if not payment_date_raw: raise ValueError('Payment date is required.')
                payment_date=date.fromisoformat(payment_date_raw)
            except (InvalidOperation,ValueError): raise ValueError('Enter a valid full payment amount and date.')
            if not amount.is_finite() or amount<=0: raise ValueError('Payment amount must be greater than zero.')
            if amount != total:
                raise ValueError(f'Full payment is required. Enter exactly {total:.2f}.')
            if amount > Decimal('99999999.99'): raise ValueError('Payment amount exceeds the allowed database precision.')
            method=request.form.get('Payment_Method','').strip()
            if method not in {'Cash','Card','Bank Transfer'}: raise ValueError('Choose Cash, Card, or Bank Transfer as the payment method.')
            cur.execute('SELECT Payment_ID FROM dbo.PAYMENT WITH (UPDLOCK,HOLDLOCK) WHERE Reservation_ID=?',rid)
            if cur.fetchone(): raise ValueError('A payment already exists for this reservation.')
            cur.execute('SELECT ISNULL(MAX(Payment_ID),0)+1 FROM dbo.PAYMENT WITH (UPDLOCK,HOLDLOCK)'); payment_id=cur.fetchone()[0]
            # Payment_Status is set to Paid only after exact full amount validation.
            cur.execute('INSERT dbo.PAYMENT (Payment_ID,Payment_Date,Amount,Payment_Method,Payment_Status,Reservation_ID) VALUES (?,?,?,?,?,?)',payment_id,payment_date,amount,method,'Paid',rid)
            if request.form.get('Create_Receipt')=='yes':
                try: issue_date=date.fromisoformat(request.form.get('Issue_Date') or date.today().isoformat())
                except ValueError: raise ValueError('Enter a valid receipt issue date.')
                cur.execute('SELECT Receipt_ID FROM dbo.RECEIPT WITH (UPDLOCK,HOLDLOCK) WHERE Payment_ID=?',payment_id)
                if cur.fetchone(): raise ValueError('A receipt already exists for this payment.')
                cur.execute('SELECT ISNULL(MAX(Receipt_ID),0)+1 FROM dbo.RECEIPT WITH (UPDLOCK,HOLDLOCK)'); receipt_id=cur.fetchone()[0]
                cur.execute('INSERT dbo.RECEIPT (Receipt_ID,Total_Amount,Issue_Date,Payment_ID) VALUES (?,?,?,?)',receipt_id,total,issue_date,payment_id)
            conn.commit()
        flash(f'Reservation #{rid} created. Total: {total:.2f}','success')
        return redirect(url_for('reservation_detail',key=rid))
    except Exception as exc:
        if conn is not None:
            try: conn.rollback()
            except Exception: pass
        flash(str(exc),'danger')
        return redirect(url_for('reservation_new',check_in=request.form.get('Check_In_Date',''),check_out=request.form.get('Check_Out_Date','')))

@app.route('/reservations/<int:key>')
def reservation_detail(key):
    header=rows('SELECT r.*,c.Name AS Customer_Name,c.Phone,c.Email,s.Name AS Staff_Name FROM dbo.RESERVATION r JOIN dbo.CUSTOMER c ON c.Customer_ID=r.Customer_ID JOIN dbo.STAFF s ON s.Staff_ID=r.Staff_ID WHERE r.Reservation_ID=?',(key,))
    if not header: return 'Reservation not found',404
    rooms=rows('SELECT rm.Room_Number,rt.Type_Name,rt.Capacity,rt.Price_Per_Night FROM dbo.RESERVATION_ROOM rr JOIN dbo.ROOM rm ON rm.Room_ID=rr.Room_ID JOIN dbo.ROOM_TYPE rt ON rt.Type_ID=rm.Type_ID WHERE rr.Reservation_ID=?',(key,))
    payments=rows('SELECT p.Payment_ID,p.Payment_Date,p.Amount,p.Payment_Method,p.Payment_Status,rc.Receipt_ID,rc.Issue_Date,rc.Total_Amount AS Receipt_Amount FROM dbo.PAYMENT p LEFT JOIN dbo.RECEIPT rc ON rc.Payment_ID=p.Payment_ID WHERE p.Reservation_ID=? ORDER BY p.Payment_ID',(key,))
    return render_template('reservation_detail.html',reservation=header[0],rooms=rooms,payments=payments)

@app.route('/customers/<int:key>')
def customer_detail(key):
    customer=rows('SELECT Customer_ID,Name,Phone,Email FROM dbo.CUSTOMER WHERE Customer_ID=?',(key,))
    if not customer: return 'Customer not found',404
    history=rows('SELECT r.Reservation_ID,r.Booking_Date,r.Check_In_Date,r.Check_Out_Date,r.Total_Amount,s.Name AS Staff_Name,STRING_AGG(CONCAT(rm.Room_Number,\' (\',rt.Type_Name,\')\'),\', \') AS Rooms,p.Payment_ID,p.Amount AS Payment_Amount,p.Payment_Status,rc.Receipt_ID,rc.Total_Amount AS Receipt_Amount FROM dbo.RESERVATION r JOIN dbo.STAFF s ON s.Staff_ID=r.Staff_ID LEFT JOIN dbo.RESERVATION_ROOM rr ON rr.Reservation_ID=r.Reservation_ID LEFT JOIN dbo.ROOM rm ON rm.Room_ID=rr.Room_ID LEFT JOIN dbo.ROOM_TYPE rt ON rt.Type_ID=rm.Type_ID LEFT JOIN dbo.PAYMENT p ON p.Reservation_ID=r.Reservation_ID LEFT JOIN dbo.RECEIPT rc ON rc.Payment_ID=p.Payment_ID WHERE r.Customer_ID=? GROUP BY r.Reservation_ID,r.Booking_Date,r.Check_In_Date,r.Check_Out_Date,r.Total_Amount,s.Name,p.Payment_ID,p.Amount,p.Payment_Status,rc.Receipt_ID,rc.Total_Amount ORDER BY r.Booking_Date DESC',(key,))
    return render_template('customer_detail.html',customer=customer[0],history=history)

@app.route('/<module>')
def listing(module):
    if module not in MODULES: return ('Not found',404)
    title, table, fields = MODULES[module]
    try:
        if module=='payments': data=rows('SELECT p.*,r.Customer_ID,c.Name AS Customer_Name FROM dbo.PAYMENT p JOIN dbo.RESERVATION r ON r.Reservation_ID=p.Reservation_ID JOIN dbo.CUSTOMER c ON c.Customer_ID=r.Customer_ID ORDER BY p.Payment_ID DESC')
        elif module=='receipts': data=rows('SELECT rc.*,p.Reservation_ID,c.Name AS Customer_Name FROM dbo.RECEIPT rc JOIN dbo.PAYMENT p ON p.Payment_ID=rc.Payment_ID JOIN dbo.RESERVATION r ON r.Reservation_ID=p.Reservation_ID JOIN dbo.CUSTOMER c ON c.Customer_ID=r.Customer_ID ORDER BY rc.Receipt_ID DESC')
        else: data = rows(f'SELECT * FROM dbo.{table} ORDER BY 1 DESC')
        choices=choices_for(module); db_error=None
    except Exception: data=[]; choices={}; db_error='Records could not be loaded. Check the database connection and try again.'
    return render_template('list.html', title=title, module=module, data=data, fields=fields, choices=choices, edit=None, PKEYS=PKEYS, db_error=db_error)

@app.route('/<module>/edit/<int:key>')
def edit(module,key):
    if module not in MODULES: return ('Not found',404)
    if module=='payments': abort(405)
    title,table,fields=MODULES[module]; pk=PKEYS[module]
    data=rows(f'SELECT * FROM dbo.{table} WHERE {pk}=?',(key,))
    if not data: return ('Record not found',404)
    record=data[0]
    if module=='reservations': record['Room_ID']=[x['Room_ID'] for x in rows('SELECT Room_ID FROM dbo.RESERVATION_ROOM WHERE Reservation_ID=?',(key,))]
    return render_template('list.html',title=title,module=module,data=rows(f'SELECT * FROM dbo.{table} ORDER BY 1 DESC'),fields=fields,choices=choices_for(module),edit=record,PKEYS=PKEYS)

@app.route('/<module>/update/<int:key>', methods=['POST'])
def update(module,key):
    if module not in MODULES: return ('Not found',404)
    if module=='payments': abort(405)
    if module=='reservations':
        flash('Use the reservation workflow to safely change room assignments.','warning')
        return redirect(url_for('listing',module=module))
    title,table,fields=MODULES[module]; pk=PKEYS[module]
    try:
        vals=[request.form.get(f,'').strip() or None for f in fields]
        if any(v is None for v in vals): raise ValueError('Please complete every field.')
        if module=='reservations':
            room_ids=[int(x) for x in request.form.getlist('Room_ID')]
            with __import__('database').connection() as conn:
                cur=conn.cursor(); cur.execute(f"UPDATE dbo.{table} SET "+','.join(f+'=?' for f in fields)+f' WHERE {pk}=?',vals+[key]); cur.execute('DELETE FROM dbo.RESERVATION_ROOM WHERE Reservation_ID=?',key)
                for room in room_ids: cur.execute('INSERT INTO dbo.RESERVATION_ROOM (Reservation_ID,Room_ID) VALUES (?,?)',key,room)
                conn.commit()
        else: query(f"UPDATE dbo.{table} SET "+','.join(f+'=?' for f in fields)+f' WHERE {pk}=?',vals+[key])
        flash('Record updated.','success')
    except Exception as exc: flash(f'Could not update record: {exc}','danger')
    return redirect(url_for('listing',module=module))

@app.route('/<module>/save', methods=['POST'])
def save(module):
    if module not in MODULES: return ('Not found',404)
    if module=='payments': abort(405)
    if module=='reservations':
        flash('Create reservations through the date and availability workflow.','warning')
        return redirect(url_for('reservation_new'))
    title, table, fields = MODULES[module]
    try:
        if module=='receipts':
            from datetime import date
            from decimal import Decimal, InvalidOperation
            try:
                payment_id=int(request.form.get('Payment_ID',''))
                amount=Decimal(request.form.get('Total_Amount','').strip())
            except (ValueError,InvalidOperation):
                raise ValueError('Select a valid payment and enter a valid receipt amount.')
            issue_date_raw=request.form.get('Issue_Date','').strip()
            try:
                if not issue_date_raw: raise ValueError
                issue_date=date.fromisoformat(issue_date_raw)
            except ValueError:
                raise ValueError('Enter a valid receipt issue date.')
            if payment_id<=0: raise ValueError('Select a valid payment.')
            if not amount.is_finite() or amount<=0: raise ValueError('Receipt amount must be greater than zero.')
            conn=None
            try:
                with __import__('database').connection() as conn:
                    cur=conn.cursor()
                    cur.execute('SELECT Amount FROM dbo.PAYMENT WITH (UPDLOCK,HOLDLOCK) WHERE Payment_ID=?',payment_id)
                    payment=cur.fetchone()
                    if not payment: raise ValueError('The selected payment does not exist.')
                    if amount != Decimal(str(payment[0])): raise ValueError('Receipt amount must exactly match the payment amount.')
                    cur.execute('SELECT Receipt_ID FROM dbo.RECEIPT WITH (UPDLOCK,HOLDLOCK) WHERE Payment_ID=?',payment_id)
                    if cur.fetchone(): raise ValueError('A receipt already exists for this payment.')
                    cur.execute('SELECT ISNULL(MAX(Receipt_ID),0)+1 FROM dbo.RECEIPT WITH (UPDLOCK,HOLDLOCK)')
                    receipt_id=cur.fetchone()[0]
                    cur.execute('INSERT INTO dbo.RECEIPT (Receipt_ID,Total_Amount,Issue_Date,Payment_ID) VALUES (?,?,?,?)',receipt_id,amount,issue_date,payment_id)
                    conn.commit()
            except Exception as exc:
                if conn is not None:
                    try: conn.rollback()
                    except Exception: pass
                # A concurrent request may win after the duplicate pre-check.
                error_text=' '.join(str(part) for part in getattr(exc,'args',()))
                if '2601' in error_text or '2627' in error_text:
                    existing=rows('SELECT Receipt_ID FROM dbo.RECEIPT WHERE Payment_ID=?',(payment_id,))
                    if existing: raise ValueError('A receipt already exists for this payment.') from exc
                raise
            flash('Receipt added.','success')
            return redirect(url_for('listing',module=module))
        values = [request.form.get(f,'').strip() or None for f in fields]
        if any(v is None for v in values): raise ValueError('Please complete every field.')
        if module == 'reservations':
            room_ids = request.form.getlist('Room_ID')
            with __import__('database').connection() as conn:
                cur=conn.cursor(); cur.execute('SELECT ISNULL(MAX(Reservation_ID),0)+1 FROM dbo.RESERVATION'); rid=cur.fetchone()[0]
                cur.execute('INSERT INTO dbo.RESERVATION (Reservation_ID,'+','.join(fields)+') VALUES ('+','.join('?' for _ in range(len(fields)+1))+')',[rid]+values)
                for room in room_ids: cur.execute('INSERT INTO dbo.RESERVATION_ROOM (Reservation_ID,Room_ID) VALUES (?,?)',rid,int(room))
                conn.commit()
        else:
            pk = {'customers':'Customer_ID','staff':'Staff_ID','room-types':'Type_ID','rooms':'Room_ID','payments':'Payment_ID','receipts':'Receipt_ID'}[module]
            with __import__('database').connection() as conn:
                cur=conn.cursor(); cur.execute(f'SELECT ISNULL(MAX({pk}),0)+1 FROM dbo.{table}'); key=cur.fetchone()[0]
                cur.execute(f"INSERT INTO dbo.{table} ({pk},{','.join(fields)}) VALUES ({','.join('?' for _ in range(len(fields)+1))})",[key]+values); conn.commit()
        flash(f'{title[:-1] if title.endswith("s") else title} added.','success')
    except Exception as exc:
        if module=='receipts' and isinstance(exc,ValueError): flash(str(exc),'danger')
        elif module=='receipts': flash('Could not save receipt. Check the selected payment and try again.','danger')
        else: flash(f'Could not save record: {exc}','danger')
    return redirect(url_for('listing', module=module))

@app.route('/<module>/delete/<int:key>', methods=['POST'])
def delete(module,key):
    if module not in MODULES: return ('Not found',404)
    if module=='payments': abort(405)
    title,table,_=MODULES[module]; pk=PKEYS[module]
    try:
        if module=='reservations':
            with __import__('database').connection() as conn:
                cur=conn.cursor(); cur.execute('DELETE FROM dbo.RESERVATION_ROOM WHERE Reservation_ID=?',key); cur.execute(f'DELETE FROM dbo.{table} WHERE {pk}=?',key); conn.commit()
        else: query(f'DELETE FROM dbo.{table} WHERE {pk}=?',(key,))
        flash('Record deleted.','success')
    except Exception as exc: flash(f'Cannot delete this record: {exc}','danger')
    return redirect(url_for('listing',module=module))

@app.route('/')
def dashboard():
    stats = {}; error = None; recent=[]; recent_payments=[]
    try:
        stats['Customers']=query('SELECT COUNT(*) AS total FROM dbo.CUSTOMER')[0]['total']
        stats['Rooms']=query('SELECT COUNT(*) AS total FROM dbo.ROOM')[0]['total']
        stats['Reservations']=query('SELECT COUNT(*) AS total FROM dbo.RESERVATION')[0]['total']
        stats['Payments']=query('SELECT COUNT(*) AS total FROM dbo.PAYMENT')[0]['total']
        stats['Available rooms']=query("SELECT COUNT(*) AS total FROM dbo.ROOM rm WHERE rm.Room_Status='Available' AND NOT EXISTS (SELECT 1 FROM dbo.RESERVATION_ROOM rr JOIN dbo.RESERVATION r ON r.Reservation_ID=rr.Reservation_ID WHERE rr.Room_ID=rm.Room_ID AND r.Check_In_Date<=CAST(GETDATE() AS DATE) AND r.Check_Out_Date>CAST(GETDATE() AS DATE))")[0]['total']
        stats['Occupied rooms']=query("SELECT COUNT(DISTINCT rr.Room_ID) AS total FROM dbo.RESERVATION_ROOM rr JOIN dbo.RESERVATION r ON r.Reservation_ID=rr.Reservation_ID WHERE r.Check_In_Date<=CAST(GETDATE() AS DATE) AND r.Check_Out_Date>CAST(GETDATE() AS DATE)")[0]['total']
        recent=query('SELECT TOP 8 r.Reservation_ID,r.Check_In_Date,r.Check_Out_Date,r.Total_Amount,c.Name AS Customer,s.Name AS Staff FROM dbo.RESERVATION r JOIN dbo.CUSTOMER c ON c.Customer_ID=r.Customer_ID JOIN dbo.STAFF s ON s.Staff_ID=r.Staff_ID ORDER BY r.Booking_Date DESC')
        recent_payments=query('SELECT TOP 6 p.Payment_ID,p.Payment_Date,p.Amount,p.Payment_Method,p.Payment_Status,p.Reservation_ID,c.Name AS Customer FROM dbo.PAYMENT p JOIN dbo.RESERVATION r ON r.Reservation_ID=p.Reservation_ID JOIN dbo.CUSTOMER c ON c.Customer_ID=r.Customer_ID ORDER BY p.Payment_Date DESC,p.Payment_ID DESC')
    except Exception as exc:
        error = f'Database unavailable: {exc}'
    return render_template('dashboard.html', stats=stats, recent=recent,recent_payments=recent_payments,error=error)

if __name__ == '__main__':
    app.run(debug=True)
