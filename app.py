from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required
from flask_bcrypt import Bcrypt
from flask import jsonify



app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'harshithacchu_123'  # Replace with a strong secret key

# Initialize extensions
db = SQLAlchemy(app)
jwt = JWTManager(app)
bcrypt = Bcrypt(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(10), nullable=False)  # 'lineman' or 'farmer'

class Lineman(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)  # Hashed password for security

class PowerStatus(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    area = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), nullable=False)
    expected_time = db.Column(db.String(50), nullable=False)

class Farmer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

class FarmerProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey('farmer.id'), unique=True, nullable=False)
    address = db.Column(db.String(255), nullable=True)
    land = db.Column(db.String(100), nullable=True)
    additional_info = db.Column(db.Text, nullable=True)
    farmer = db.relationship('Farmer', backref=db.backref('profile', uselist=False))

# Create tables
with app.app_context():
    db.create_all()


# **Routes**

@app.route('/')
def home():
    return render_template('index.html')

# Render Lineman Registration Page
@app.route('/lineman_register', methods=['GET'])
def lineman_register_page():
    return render_template('lineman_register.html')

# Handle Lineman Registration
@app.route('/lineman_register', methods=['GET', 'POST'])
def lineman_register():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        password = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')

        # Check if the lineman already exists
        existing_lineman = Lineman.query.filter((Lineman.email == email) | (Lineman.phone == phone)).first()
        if existing_lineman:
            return "User with this email or phone number already exists!", 400

        # Save lineman data into the database
        new_lineman = Lineman(name=name, phone=phone, email=email, password=password)
        db.session.add(new_lineman)
        db.session.commit()

        return redirect(url_for('lineman_login'))  # Redirect to login page after successful registration

    return render_template('lineman_register.html')




# **Login Routes**
@app.route('/lineman_login', methods=['GET', 'POST'])
def lineman_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        lineman = Lineman.query.filter_by(email=email).first()
        if lineman and bcrypt.check_password_hash(lineman.password, password):
            session['lineman_id'] = lineman.id
            return redirect(url_for('lineman_dashboard'))  
        
        return render_template('lineman_login.html', error="Invalid email or password")

    return render_template('lineman_login.html')

# Lineman Dashboard Route
@app.route('/lineman_dashboard')
def lineman_dashboard():
    if 'lineman_id' not in session:
        return redirect(url_for('lineman_login'))  # Redirect if not logged in
    return render_template('lineman_dashboard.html')





@app.route('/update_power_status', methods=['GET', 'POST'])
def update_power_status():
    if 'lineman_id' not in session:
        return redirect(url_for('lineman_login'))

    if request.method == 'POST':
        area = request.form['area']
        status = request.form['status']
        expected_time = request.form['expected_time']

        new_status = PowerStatus(area=area, status=status, expected_time=expected_time)
        db.session.add(new_status)
        db.session.commit()

        flash("Power status updated successfully!", "success")
        return redirect(url_for('view_power_report'))

    return render_template('update_power_status.html')



@app.route('/view_power_report')
def view_power_report():
    if 'lineman_id' not in session:
        return redirect(url_for('lineman_login'))
    power_reports = PowerStatus.query.order_by(PowerStatus.id.desc()).all()
    return render_template('view_power_report.html', power_reports=power_reports)


@app.route('/get_power_status')
def get_power_status():
    area = request.args.get('area')
    if not area:
        return jsonify({"error": "Area not specified"}), 400

    # Get latest status for the area
    report = PowerStatus.query.filter_by(area=f"Area {area}").order_by(PowerStatus.id.desc()).first()

    if not report:
        return jsonify({"area": f"Area {area}", "status": "No Data", "time": "N/A"})

    return jsonify({
        "area": report.area,
        "status": report.status,
        "time": report.expected_time
    })

@app.route('/logout')
def logout():
    # Perform logout logic here (e.g., session clearing)
    session.clear()
    return redirect(url_for('home'))  # Redirect to the login page or home page











@app.route('/farmer_register', methods=['GET', 'POST'])
def farmer_register():
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        email = request.form.get('email')
        password = request.form.get('password')

        # Check if any field is empty (extra validation)
        if not name or not phone or not email or not password:
            return render_template('farmer_register.html', error="All fields are required.")

        # Check if the phone number is already registered
        existing_farmer = Farmer.query.filter_by(phone=phone).first()
        if existing_farmer:
            return render_template('farmer_register.html', error="Phone number already registered!")

        # Hash password and store in DB
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_farmer = Farmer(name=name, phone=phone, email=email, password=hashed_password)

        db.session.add(new_farmer)
        db.session.commit()

        return redirect(url_for('farmer_login'))  # Redirect to login page after registration

    return render_template('farmer_register.html')  # Show registration page




@app.route('/farmer_login', methods=['GET', 'POST'])
def farmer_login():
    if request.method == 'POST':
        phone = request.form['phone']
        password = request.form['password']
        
        farmer = Farmer.query.filter_by(phone=phone).first()
        if farmer:
            print(f"Found farmer: {farmer.name}")  # Debugging
        else:
            print("Farmer not found!")  # Debugging
        
        if farmer and bcrypt.check_password_hash(farmer.password, password):
            session['farmer_id'] = farmer.id
            session['farmer_name'] = farmer.name
            print("Login successful!")  # Debugging
            return redirect(url_for('farmer_dashboard'))  
        
        print("Invalid login attempt!")  # Debugging
        return render_template('farmer_login.html', error="Invalid phone number or password")

    return render_template('farmer_login.html')





@app.route('/farmer_dashboard')
def farmer_dashboard():
    if 'farmer_id' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('farmer_login'))
    
    return render_template('farmer_dashboard.html')




@app.route('/view_power_status')
def view_power_status():
    if 'farmer_id' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('farmer_login'))

    # Fetch power status data from database
    power_reports = PowerStatus.query.all()  # Ensure PowerStatus model exists

    return render_template('View_Power_Status.html', power_reports=power_reports)


@app.route('/farmer_profile', methods=['GET', 'POST'])
def farmer_profile():
    if 'farmer_id' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('farmer_login'))

    farmer = Farmer.query.get(session['farmer_id'])
    profile = FarmerProfile.query.filter_by(farmer_id=farmer.id).first()

    if request.method == 'POST':
        # Update main farmer info
        farmer.name = request.form.get('name')
        farmer.phone = request.form.get('phone')
        farmer.email = request.form.get('email')

        # Update profile info
        address = request.form.get('address')
        land = request.form.get('land')

        if profile:
            profile.address = address
            profile.land = land
        else:
            profile = FarmerProfile(
                farmer_id=farmer.id,
                address=address,
                land=land
            )
            db.session.add(profile)

        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for('farmer_profile'))

    return render_template('farmer_profile.html', farmer=farmer, profile=profile)


# API to fetch farmer profile details (for frontend AJAX)
@app.route('/get_farmer_profile', methods=['GET'])
def get_farmer_profile():
    if 'farmer_id' not in session:
        return jsonify({'error': 'Unauthorized access'}), 401

    farmer = Farmer.query.get(session['farmer_id'])
    profile = FarmerProfile.query.filter_by(farmer_id=farmer.id).first()

    profile_data = {
        'name': farmer.name,
        'phone': farmer.phone,
        'email': farmer.email,
        'address': profile.address if profile else '',
        'land': profile.land if profile else '',
        'additional_info': profile.additional_info if profile else ''
    }

    return jsonify(profile_data)











# 🚜 Farmer Logout Route
@app.route('/farmer_logout')
def farmer_logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('home'))  # Redirect to login page


if __name__ == '__main__':
    app.run(debug=True)
