from flask import Flask, render_template, request, redirect, url_for, session, jsonify, make_response, flash
import mysql.connector
from datetime import datetime
from passlib.hash import sha256_crypt
import hashlib
import gc
from functools import wraps
import bcrypt

app = Flask(__name__)
app.secret_key = 'your_secret_key'
app.config['TEMPLATES_AUTO_RELOAD'] = True

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='Omar256Fathy',
        database='horizontravel'
    )

# Utility functions for database operations
def update_password(user_id, new_password):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET password_hash = %s WHERE id = %s", (new_password, user_id))
    conn.commit()
    cursor.close()
    conn.close()

def manage_journey(action, journey_data):
    conn = get_db_connection()
    cursor = conn.cursor()
    if action == 'add':
        cursor.execute("INSERT INTO journeys (deptCity, arrivCity, price) VALUES (%s, %s, %s)", 
                       (journey_data['deptCity'], journey_data['arrivCity'], journey_data['price']))
    elif action == 'update':
        cursor.execute("UPDATE journeys SET deptCity = %s, arrivCity = %s, price = %s WHERE id = %s", 
                       (journey_data['deptCity'], journey_data['arrivCity'], journey_data['price'], journey_data['id']))
    elif action == 'delete':
        cursor.execute("DELETE FROM journeys WHERE id = %s", (journey_data['id'],))
    conn.commit()
    cursor.close()
    conn.close()

def manage_price(journey_id, new_price):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE journeys SET price = %s WHERE id = %s", (new_price, journey_id))
    conn.commit()
    cursor.close()
    conn.close()

def check_booking_status(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM bookings WHERE idBooking = %s", (booking_id,))
    booking = cursor.fetchone()
    cursor.close()
    conn.close()
    return booking

def generate_monthly_sales_report(month, year):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT SUM(totFare) as total_sales, COUNT(*) as total_bookings 
        FROM bookings 
        WHERE MONTH(deptDate) = %s AND YEAR(deptDate) = %s
    """, (month, year))
    report = cursor.fetchone()
    cursor.close()
    conn.close()
    return report

def get_customer_statistics():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT users.name, COUNT(bookings.idBooking) as total_bookings 
        FROM users 
        LEFT JOIN bookings ON users.id = bookings.user_id 
        GROUP BY users.id
    """)
    statistics = cursor.fetchall()
    cursor.close()
    conn.close()
    return statistics


def calculate_discount(dept_date, tot_fare):
    days_in_advance = (dept_date - datetime.now().date()).days
    if 80 <= days_in_advance <= 90:
        discount = 0.25
    elif 60 <= days_in_advance <= 79:
        discount = 0.15
    elif 45 <= days_in_advance <= 59:
        discount = 0.10
    else:
        discount = 0
    final_price = tot_fare - (tot_fare * discount)
    return discount * 100, final_price  # Return discount percentage and final price


def calculate_cancellation_fee(dept_date, tot_fare):
    days_to_departure = (dept_date - datetime.now().date()).days
    if days_to_departure > 60:
        cancellation_fee = 0
    elif 30 <= days_to_departure <= 60:
        cancellation_fee = tot_fare * 0.40
    else:
        cancellation_fee = tot_fare
    return cancellation_fee


def hash_existing_passwords():
    conn = mysql.connector.connect(
        host='localhost',
        user='root',
        password='Omar256Fathy',
        database='horizontravel'
    )
    cursor = conn.cursor(dictionary=True)

    # Fetch all users with plain text passwords
    cursor.execute("SELECT id, password_hash FROM users")
    users = cursor.fetchall()
    print(f"Fetched users: {users}")  # Debug: Log all fetched users

    for user in users:
        if not user['password_hash'].startswith('$2b$'):  # Check if the password is already hashed
            hashed_password = bcrypt.hashpw(user['password_hash'].encode('utf-8'), bcrypt.gensalt())
            cursor.execute("UPDATE users SET password_hash = %s WHERE id = %s", (hashed_password.decode('utf-8'), user['id']))
            print(f"Updated password for user ID {user['id']}")  # Debug: Log updated user ID

    conn.commit()
    cursor.close()
    conn.close()

hash_existing_passwords()

def hash_existing_admin_passwords():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch all admins with plain text passwords
    cursor.execute("SELECT id, password_hash FROM admins")
    admins = cursor.fetchall()
    print(f"Fetched admins: {admins}")  # Debug: Log all fetched admins

    for admin in admins:
        if not admin['password_hash'].startswith('$2b$'):  # Check if the password is already hashed
            hashed_password = bcrypt.hashpw(admin['password_hash'].encode('utf-8'), bcrypt.gensalt())
            cursor.execute("UPDATE admins SET password_hash = %s WHERE id = %s", 
                           (hashed_password.decode('utf-8'), admin['id']))
            print(f"Updated password for admin ID {admin['id']}")  # Debug: Log updated admin ID

    conn.commit()
    cursor.close()
    conn.close()

# Call the function to hash existing admin passwords
hash_existing_admin_passwords()

# Flask routes
@app.route('/home')
@app.route('/index')
@app.route('/')
def index():
    if 'user_id' in session:
        name = session['name']
        return render_template('HT.html', name=name)
    else:
        return render_template('HT.html', name=None)

# Admin login required decorator
def admin_login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'admin_id' in session:
            return f(*args, **kwargs)
        else:
            flash('You need to log in as an admin first.', 'error')
            return redirect(url_for('admin_login'))
    return wrap

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        password = "Omar256Fathy"
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        print(hashed_password.decode('utf-8'))

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM admins WHERE email = %s", (email,))
        admin = cursor.fetchone()
        conn.close()

        if admin and bcrypt.checkpw(password.encode('utf-8'), admin['password_hash'].encode('utf-8')):
            session['admin_id'] = admin['id']
            session['admin_name'] = admin['name']
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid email or password. Please try again.', 'error')
            return redirect(url_for('admin_login'))

    return render_template('AdminLogin.html')

@app.route('/admin_dashboard')
@admin_login_required
def admin_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Monthly Sales Report
    cursor.execute("""
        SELECT 
            MONTH(deptDate) AS month, 
            YEAR(deptDate) AS year, 
            SUM(totFare) AS total_sales, 
            COUNT(*) AS total_bookings 
        FROM bookings 
        WHERE status = 'Confirmed'
        GROUP BY YEAR(deptDate), MONTH(deptDate);
    """)
    monthly_sales = cursor.fetchall()

    # Sales for Each Journey
    cursor.execute("""
        SELECT 
            r.deptCity, 
            r.arrivCity, 
            COUNT(b.idBooking) AS total_bookings, 
            SUM(b.totFare) AS total_sales 
        FROM bookings b
        JOIN routes r ON b.idRoutes = r.idRoutes
        WHERE b.status = 'Confirmed'
        GROUP BY r.deptCity, r.arrivCity;
    """)
    journey_sales = cursor.fetchall()

    # Top Customers
    cursor.execute("""
        SELECT 
            u.name, 
            u.email, 
            COUNT(b.idBooking) AS total_bookings, 
            SUM(b.totFare) AS total_spent 
        FROM users u
        JOIN bookings b ON u.id = b.user_id
        WHERE b.status = 'Confirmed'
        GROUP BY u.id
        ORDER BY total_spent DESC
        LIMIT 5;
    """)
    top_customers = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'AdminDashboard.html', 
        monthly_sales=monthly_sales, 
        journey_sales=journey_sales, 
        top_customers=top_customers, 
    )

@app.route('/admin_logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

@app.route('/update_admin_password', methods=['GET', 'POST'])
@admin_login_required
def update_admin_password():
    if request.method == 'POST':
        new_password = request.form['new_password']
        admin_id = session['admin_id']

        # Hash the new password
        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE admins SET password_hash = %s WHERE id = %s", (new_password, admin_id))
        conn.commit()
        conn.close()

        flash('Password updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))

    return render_template('UpdateAdminPassword.html')

@app.route('/update_user_password', methods=['GET', 'POST'])
@admin_login_required
def update_user_password():
    if request.method == 'POST':
        user_id = request.form['user_id']
        new_password = request.form['new_password']

        # Hash the new password
        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt())

        # Update the user's password in the database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET password_hash = %s WHERE id = %s", (hashed_password, user_id))
        conn.commit()
        cursor.close()
        conn.close()

        flash('User password updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))

    # Fetch all users to display in the form
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, name, email FROM users")
    users = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('UpdateUserPassword.html', users=users)

@app.route('/manage_journeys', methods=['GET', 'POST'])
@admin_login_required
def manage_journeys():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        action = request.form['action']
        if action == 'add':
            dept_city = request.form['deptCity']
            arriv_city = request.form['arrivCity']
            price = request.form['price']
            cursor.execute("INSERT INTO journeys (deptCity, arrivCity, price) VALUES (%s, %s, %s)", 
                           (dept_city, arriv_city, price))
            flash('Journey added successfully!', 'success')
        elif action == 'update':
            journey_id = request.form['journey_id']
            dept_city = request.form['deptCity']
            arriv_city = request.form['arrivCity']
            price = request.form['price']
            cursor.execute("UPDATE journeys SET deptCity = %s, arrivCity = %s, price = %s WHERE id = %s", 
                           (dept_city, arriv_city, price, journey_id))
            flash('Journey updated successfully!', 'success')
        elif action == 'delete':
            journey_id = request.form['journey_id']
            cursor.execute("DELETE FROM journeys WHERE id = %s", (journey_id,))
            flash('Journey removed successfully!', 'success')

        conn.commit()

    # Fetch all journeys to display
    cursor.execute("SELECT * FROM journeys")
    journeys = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('ManageJourneys.html', journeys=journeys)

@app.route('/manage_prices', methods=['GET', 'POST'])
@admin_login_required
def manage_prices():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        journey_id = request.form['journey_id']
        new_price = request.form['new_price']
        cursor.execute("UPDATE journeys SET price = %s WHERE id = %s", (new_price, journey_id))
        conn.commit()
        flash('Price updated successfully!', 'success')

    # Fetch all journeys to display
    cursor.execute("SELECT * FROM journeys")
    journeys = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('ManagePrices.html', journeys=journeys)

@app.route('/check_booking_status', methods=['GET', 'POST'])
@admin_login_required
def check_booking_status():
    booking = None
    if request.method == 'POST':
        booking_id = request.form['booking_id']

        # Fetch booking details from the database
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT b.idBooking, b.deptDate, b.arrivDate, b.noOfSeats, b.totFare, b.status,
                   r.deptCity, r.arrivCity
            FROM bookings b
            JOIN routes r ON b.idRoutes = r.idRoutes
            WHERE b.idBooking = %s
        """, (booking_id,))
        booking = cursor.fetchone()

        if not booking:
            flash('Booking not found.', 'error')
            return render_template('BookingStatuses.html', booking=None)

        # Automatically update the booking status to "Confirmed" if not already confirmed
        if booking['status'] != 'Confirmed':
            cursor.execute("UPDATE bookings SET status = 'Confirmed' WHERE idBooking = %s", (booking_id,))
            conn.commit()
            booking['status'] = 'Confirmed'  # Update the status in the fetched data

        cursor.close()
        conn.close()

    return render_template('BookingStatuses.html', booking=booking)

@app.route('/manage_users', methods=['GET', 'POST'])
@admin_login_required
def manage_users():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        action = request.form['action']
        if action == 'update':
            user_id = request.form['user_id']
            name = request.form['name']
            email = request.form['email']
            cursor.execute("UPDATE users SET name = %s, email = %s WHERE id = %s", (name, email, user_id))
            flash('User details updated successfully!', 'success')
        elif action == 'delete':
            user_id = request.form['user_id']
            cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
            flash('User removed successfully!', 'success')

        conn.commit()

    # Fetch all users to display
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('ManageUsers.html', users=users)

@app.route('/monthly_sales_report')
@admin_login_required
def monthly_sales_report():
    # Logic for generating monthly sales report
    return render_template('MonthlySalesReport.html')

@app.route('/customer_statistics')
@admin_login_required
def customer_statistics():
    # Logic for displaying customer statistics
    return render_template('CustomerStatistics.html')

@app.route('/LoginPage', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        remember = request.form.get('remember')

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        conn.close()

        if user:
            print(f"Entered password: {password}")  # Debug: Print the entered password
            print(f"Stored hashed password: {user['password_hash']}")  # Debug: Print the stored hashed password
            password_match = bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8'))
            print(f"Password match: {password_match}")  # Debug: Print the result of bcrypt.checkpw

            if password_match:
                session['user_id'] = user['id']
                session['name'] = user['name']

                # Redirect to the main page (index)
                resp = make_response(redirect(url_for('index')))
                if remember:
                    resp.set_cookie('email', email, max_age=60*60*24*7)  # Remember for 1 week
                else:
                    resp.set_cookie('email', '', expires=0)

                print("Redirecting to:", url_for('index'))  # Debug: Log the redirection
                return resp
            else:
                print("Password mismatch")  # Debug: Log password mismatch
        else:
            print("User not found")  # Debug: Log user not found

        flash('Invalid email or password. Please try again.', 'error')
        return redirect(url_for('login'))

    email = request.cookies.get('email')
    return render_template('LoginPage.html', email=email)

@app.route('/RegistrationPage', methods=['GET', 'POST'])
def RegistrationPage():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        # Hash the password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        print(f"Hashed password for {email}: {hashed_password.decode('utf-8')}")  # Debug: Print the hashed password

        conn = get_db_connection()
        cursor = conn.cursor()

        # Check if the email already exists
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        existing_user = cursor.fetchone()
        if existing_user:
            flash('Email already exists. Please use a different email.', 'error')
            cursor.close()
            conn.close()
            return redirect(url_for('RegistrationPage'))

        # Insert the user into the database
        cursor.execute("INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)", 
                       (name, email, hashed_password.decode('utf-8')))
        print(f"Inserted user: {name}, {email}")  # Debug: Log the inserted user
        conn.commit()
        cursor.close()
        conn.close()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('RegistrationPage.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' in session:
        return f"Welcome {session['name']}! This is your dashboard."
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    resp = make_response(redirect(url_for('login')))
    resp.set_cookie('email', '', expires=0)
    return resp

def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'user_id' in session:  # Check if the user is logged in
            return f(*args, **kwargs)
        else:
            flash('You need to log in first.', 'error')
            return redirect(url_for('login'))
    return wrap

@app.route('/TrainTravel')
def TrainTravelpage():
    return render_template('TrainTravel.html')

@app.route('/CoachTravel')
def CoachTravelpage():
    return render_template('CoachTravel.html')

@app.route('/AirTravel')
def AirTravelpage():
    return render_template('AirTravel.html')

@app.route('/CoachBooking')
@login_required
def CoachBookingPage():
	conn = get_db_connection()
	if conn != None:    #Checking if connection is None         
		print('MySQL Connection is established')                          
		dbcursor = conn.cursor()    #Creating cursor object            
		dbcursor.execute('SELECT DISTINCT deptCity FROM routes;')   
		#print('SELECT statement executed successfully.')             
		rows = dbcursor.fetchall()                                    
		dbcursor.close()              
		conn.close() #Connection must be 
		cities = []
		for city in rows:
			city = str(city).strip("(")
			city = str(city).strip(")")
			city = str(city).strip(",")
			city = str(city).strip("'")
			cities.append(city)
		return render_template('CoachBooking.html', departurelist=cities)
	else:
		print('DB connection Error')
		return 'DB Connection Error'
	
@app.route('/returncity/')
def return_city():
    deptcity = request.args.get('q')
    print(f"Departure city received: {deptcity}")  # Debug: Check the received departure city
    conn = get_db_connection()
    if conn is not None:
        dbcursor = conn.cursor()
        dbcursor.execute('SELECT DISTINCT arrivCity FROM routes WHERE deptCity = %s;', (deptcity,))
        rows = dbcursor.fetchall()
        print(f"Arrival cities fetched: {rows}")  # Debug: Check the fetched arrival cities
        dbcursor.close()
        conn.close()

        cities = [row[0] for row in rows]
        print(f"Processed arrival cities: {cities}")  # Debug: Print the processed list of arrival cities
        return jsonify({'returncities': cities})
    else:
        print("DB connection error")  # Debug: Log DB connection error
        return jsonify({'error': 'DB connection error'})

@app.route('/selectBooking/', methods=['POST'])
def selectBooking():
    departcity = request.form.get('departureslist')
    arrivalcity = request.form.get('arrivalslist')
    outdate = request.form.get('outdate')
    returndate = request.form.get('returndate')
    adultseats = int(request.form.get('adultseats', 0))
    childseats = int(request.form.get('childseats', 0))
    seat_type = request.form.get('seat_type', 'Economy')

    if not departcity or not arrivalcity:
        flash('Please select both departure and arrival cities.', 'error')
        return redirect(url_for('index'))

    lookupdata = [departcity, arrivalcity, outdate, returndate, adultseats, childseats, seat_type]

    conn = get_db_connection()
    if conn is not None:
        print('MySQL Connection is established')
        dbcursor = conn.cursor(dictionary=True)
        dbcursor.execute('SELECT * FROM routes WHERE deptCity = %s AND arrivCity = %s;', (departcity, arrivalcity))
        rows = dbcursor.fetchall()

        datarows = []
        for row in rows:
            data = dict(row)
            economy_fare = data.get('economyFare', 0)  # Default to 0 if economyFare is None

            if seat_type == 'Business':
                fare = (data['businessFare'] * adultseats) + (data['businessFare'] * 0.5 * childseats)
                available_seats = data['businessSeats']
            else:  # Economy
                fare = (data['economyFare'] * adultseats) + (data['economyFare'] * 0.5 * childseats)
                available_seats = data['economySeats']

            data['fare'] = fare
            data['available_seats'] = available_seats
            datarows.append(data)

        dbcursor.close()
        conn.close()

        return render_template('booking_start.html', resultset=datarows, lookupdata=lookupdata)
    else:
        print('DB connection Error')
        flash('Database connection error.', 'error')
        return redirect(url_for('index'))

	
@app.route('/booking_confirm/', methods=['POST', 'GET'])
def booking_confirm():
    if request.method == 'POST':
        # Retrieve booking details from the form
        booking_data = {
            'idRoutes': request.form.get('bookingchoice'),
            'deptCity': request.form.get('deptcity'),
            'arrivCity': request.form.get('arrivcity'),
            'deptDate': request.form.get('outdate'),
            'arrivDate': request.form.get('returndate'),
            'adultSeats': int(request.form.get('adultseats', 0)),
            'childSeats': int(request.form.get('childseats', 0)),
            'seatType': request.form.get('seat_type'),
        }

        # Calculate total seats
        booking_data['noOfSeats'] = booking_data['adultSeats'] + booking_data['childSeats']

        # Calculate total fare
        conn = get_db_connection()
        if conn is not None:
            dbcursor = conn.cursor(dictionary=True)
            dbcursor.execute('SELECT * FROM routes WHERE idRoutes = %s', (booking_data['idRoutes'],))
            route = dbcursor.fetchone()

            if route:
                if booking_data['seatType'] == 'Business':
                    booking_data['totFare'] = (route['businessFare'] * booking_data['adultSeats']) + \
                                              (route['businessFare'] * 0.5 * booking_data['childSeats'])
                else:  # Economy
                    booking_data['totFare'] = (route['economyFare'] * booking_data['adultSeats']) + \
                                              (route['economyFare'] * 0.5 * booking_data['childSeats'])
            else:
                flash('Route not found.', 'error')
                return redirect(url_for('index'))

            # Insert the booking into the database
            sql = """
                INSERT INTO bookings (deptDate, arrivDate, idRoutes, noOfSeats, totFare, user_id, seatType, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            dbcursor.execute(sql, (
                booking_data['deptDate'],
                booking_data['arrivDate'],
                booking_data['idRoutes'],
                booking_data['noOfSeats'],
                booking_data['totFare'],  # Include totFare
                session['user_id'],
                booking_data['seatType'],
                'Confirmed'
            ))
            conn.commit()

            # Get the last inserted booking ID
            booking_id = dbcursor.lastrowid
            dbcursor.close()
            conn.close()

            # Redirect to the booking receipt page
            return redirect(url_for('booking_receipt', booking_id=booking_id))
        else:
            flash('Database connection error.', 'error')
            return redirect(url_for('index'))

    elif request.method == 'GET':
        booking_data = session.get('booking_data')

        if not booking_data:
            flash('No booking data found. Please start the booking process again.', 'error')
            return redirect(url_for('index'))

        return render_template('booking_confirm.html', booking_data=booking_data)
    
@app.route ('/dumpsVar/', methods = ['POST', 'GET'])

def dumpVar():
	if request.method == 'POST':
		result = request.form
		output = "<H2>Data Received: </H2></br>"
		output += "Number of Data Fields : " + str(len(result))
		for key in list(result.keys()):
			output = output + " </br> " + key + " : " + result.get(key)
		return output
	else:
		result = request.args
		output = "<H2>Data Received: </H2></br>"
		output += "Number of Data Fields : " + str(len(result))
		for key in list(result.keys()):
			output = output + " </br> " + key + " : " + result.get(key)
		return output  
    

@app.route('/TrainBooking')
@login_required
def TrainBookingPage():
    conn = get_db_connection()
    if conn is not None:  # Checking if connection is None
        print('MySQL Connection is established')
        dbcursor = conn.cursor()  # Creating cursor object
        dbcursor.execute('SELECT DISTINCT deptCity FROM routes;')  # Fetch distinct departure cities
        rows = dbcursor.fetchall()
        dbcursor.close()
        conn.close()  # Close the connection

        # Process the rows to extract city names
        cities = [str(city[0]) for city in rows]
        print(f"Cities passed to template: {cities}")  # Debug: Print the cities
        print(f"Raw rows fetched from database: {rows}")
        print(f"Cities passed to template: {cities}")
        return render_template('TrainBooking.html', departurelist=cities)
    else:
        print('DB connection Error')
        return 'DB Connection Error'
    
@app.route('/selectTrainBooking/', methods=['POST', 'GET'])
def selectTrainBooking():
    if request.method == 'POST':
        # Retrieve form data
        departcity = request.form['departureslist']
        arrivalcity = request.form['arrivalslist']
        outdate = request.form['outdate']
        returndate = request.form['returndate']
        adultseats = int(request.form['adultseats'])
        childseats = int(request.form['childseats'])
        seat_type = request.form.get('seat_type', 'Economy')  # Default to Economy
        lookupdata = [departcity, arrivalcity, outdate, returndate, adultseats, childseats, seat_type]

        # Normalize the variable names to match the database column names
        departcity = departcity.strip().title()
        arrivalcity = arrivalcity.strip().title()

        # Connect to the database
        conn = get_db_connection()
        if conn is not None:
            print('MySQL Connection is established')
            dbcursor = conn.cursor(dictionary=True)
            dbcursor.execute('SELECT * FROM routes WHERE deptCity = %s AND arrivCity = %s;', (departcity, arrivalcity))
            rows = dbcursor.fetchall()
            print(f"Rows fetched from database: {rows}")  # Debug: Check the fetched rows

            datarows = []
            for row in rows:
                data = dict(row)
                if seat_type == 'Business':
                    fare = (data['businessFare'] * adultseats) + (data['businessFare'] * 0.5 * childseats)
                    available_seats = data['businessSeats']
                else:  # Economy
                    fare = (data['economyFare'] * adultseats) + (data['economyFare'] * 0.5 * childseats)
                    available_seats = data['economySeats']

                data['fare'] = fare
                data['available_seats'] = available_seats
                datarows.append(data)

            dbcursor.close()
            conn.close()

            return render_template('selectTrainBooking.html', resultset=datarows, lookupdata=lookupdata)
        else:
            print('DB connection Error')
            return redirect(url_for('index'))

@app.route('/AirBooking')
@login_required
def AirBookingPage():
    conn = get_db_connection()
    if conn is not None:  # Checking if connection is None
        print('MySQL Connection is established')
        dbcursor = conn.cursor()  # Creating cursor object
        dbcursor.execute('SELECT DISTINCT deptCity FROM routes;')  # Fetch distinct departure cities
        rows = dbcursor.fetchall()
        dbcursor.close()
        conn.close()  # Close the connection

        # Process the rows to extract city names
        cities = [str(city[0]) for city in rows]
        return render_template('AirBooking.html', departurelist=cities)
    else:
        print('DB connection Error')
        return 'DB Connection Error'
    
@app.route('/selectAirBooking/', methods=['POST', 'GET'])
def selectAirBooking():
    if request.method == 'POST':
        # Retrieve form data
        departcity = request.form['departureslist']
        arrivalcity = request.form['arrivalslist']
        outdate = request.form['outdate']
        returndate = request.form['returndate']
        adultseats = int(request.form['adultseats'])
        childseats = int(request.form['childseats'])
        seat_type = request.form.get('seat_type', 'Economy')  # Default to Economy
        lookupdata = [departcity, arrivalcity, outdate, returndate, adultseats, childseats, seat_type]

        # Normalize the variable names to match the database column names
        departcity = departcity.strip().title()
        arrivalcity = arrivalcity.strip().title()

        # Connect to the database
        conn = get_db_connection()
        if conn is not None:
            print('MySQL Connection is established')
            dbcursor = conn.cursor(dictionary=True)
            dbcursor.execute('SELECT * FROM routes WHERE deptCity = %s AND arrivCity = %s;', (departcity, arrivalcity))
            rows = dbcursor.fetchall()
            print(f"Rows fetched from database: {rows}")  # Debug: Check the fetched rows

            datarows = []
            for row in rows:
                data = dict(row)
                if seat_type == 'Business':
                    fare = (data['businessFare'] * adultseats) + (data['businessFare'] * 0.5 * childseats)
                    available_seats = data['businessSeats']
                else:  # Economy
                    fare = (data['economyFare'] * adultseats) + (data['economyFare'] * 0.5 * childseats)
                    available_seats = data['economySeats']

                data['fare'] = fare
                data['available_seats'] = available_seats
                datarows.append(data)

            dbcursor.close()
            conn.close()

            return render_template('selectAirBooking.html', resultset=datarows, lookupdata=lookupdata)
        else:
            print('DB connection Error')
            return redirect(url_for('index'))
        
@app.route('/booking_receipt/<int:booking_id>')
@login_required
def booking_receipt(booking_id):
    conn = get_db_connection()
    if conn is not None:
        print('MySQL Connection is established')
        print(f"Fetching booking details for booking_id: {booking_id}")
        dbcursor = conn.cursor(dictionary=True)
        dbcursor.execute('SELECT * FROM bookings WHERE idBooking = %s', (booking_id,))
        booking = dbcursor.fetchone()
        print(f"Booking details fetched: {booking}")

        if booking:
            dbcursor.execute('SELECT * FROM routes WHERE idRoutes = %s', (booking['idRoutes'],))
            route = dbcursor.fetchone()
            print(f"Route details fetched: {route}")

            dbcursor.close()
            conn.close()

            # Pass booking and route details to the template
            return render_template('booking_receipt.html', booking=booking, route=route)
        else:
            flash('Booking not found.', 'error')
            return redirect(url_for('index'))
    else:
        print('DB connection Error')
        return redirect(url_for('index'))
    
@app.route('/publish_receipt/<int:booking_id>', methods=['GET'])
@admin_login_required
def publish_receipt(booking_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch booking details along with route details
    cursor.execute("""
        SELECT 
            b.idBooking, b.deptDate, b.arrivDate, b.noOfSeats, b.totFare, b.status,
            r.deptCity, r.arrivCity
        FROM bookings b
        JOIN routes r ON b.idRoutes = r.idRoutes
        WHERE b.idBooking = %s
    """, (booking_id,))
    booking = cursor.fetchone()

    if not booking:
        flash('Booking not found.', 'error')
        return redirect(url_for('check_booking_status'))

    # Update the booking status to "Confirmed"
    if booking['status'] != 'Confirmed':
        cursor.execute("UPDATE bookings SET status = 'Confirmed' WHERE idBooking = %s", (booking_id,))
        conn.commit()

    cursor.close()
    conn.close()

    # Pass the booking and route details to the template
    return render_template('booking_receipt.html', booking=booking)
    
@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '-1'
    return response
        
if __name__ == '__main__':
    app.run(debug=True, port=5003)




# Student Name: Omar Abdelatty
# Studenet ID:23077327
# admin username: admin@example.com 
# admin password: Omar256Fathy 


