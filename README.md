# Power-Alert-for-Farmers

[![CI](https://github.com/harshith1432/Power-Alert-for-Farmers/actions/workflows/ci.yml/badge.svg)](https://github.com/harshith1432/Power-Alert-for-Farmers/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python](https://img.shields.io/badge/python-3.12-blue.svg)

## Overview
**Power Alert for Farmers** is a web-based application designed to help farmers stay informed about power supply status in their agricultural areas. It facilitates communication between Linemen (who update power status) and Farmers (who view the status), ensuring better planning for agricultural activities.

## Features

### 🚜 For Farmers:
- **Registration & Login**: Secure access to the dashboard.
- **View Power Status**: Check real-time power availability and expected restoration times for their specific area.
- **Profile Management**: Update contact details and land information.

### ⚡ For Linemen:
- **Registration & Login**: Secure access for authorized personnel.
- **Update Power Status**: Report power cuts, maintenance schedules, and expected restoration times.
- **View Reports**: Access a history of power status updates.

## Technology Stack
- **Backend**: Python, Flask
- **Database**: SQLite (via SQLAlchemy)
- **Frontend**: HTML, CSS, JavaScript
- **Authentication**: Flask-Bcrypt, Flask-Login logic

## Installation & Setup

1. **Clone the Repository**
   ```bash
   git clone https://github.com/harshith1432/Power-Alert-for-Farmers.git
   cd Power-Alert-for-Farmers
   ```

2. **Create a Virtual Environment (Optional but Recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install flask flask-sqlalchemy flask-bcrypt flask-jwt-extended
   ```

4. **Run the Application**
   ```bash
   python app.py
   ```

5. **Access the App**
   Open your browser and navigate to `http://127.0.0.1:5000/`.

## Usage
1. **Lineman**: Register an account, log in, and post updates about power status in different areas.
2. **Farmer**: Register, log in, and view the status for your area to plan irrigation and other tasks.

## License
This project is open-source and available for educational and practical use.
