# Horizon Travel Admin Web Application

## Overview
The Horizon Travel Admin Web Application is designed to facilitate the management of travel bookings, journeys, and user accounts. This application provides a user-friendly interface for administrators to perform various tasks related to travel management.

## Features
- **Admin Login/Logout**: Secure login for administrators to access the management dashboard.
- **Password Management**: Ability to update passwords for both admins and users.
- **Booking Statuses**: Check the status of specific bookings to assist customers.
- **Reports Generation**: Generate monthly sales reports and customer statistics for better decision-making.

## Project Structure
```
horizon_travel
├── templates
│   ├── AdminLogin.html
│   ├── AdminDashboard.html
│   ├── ManageJourneys.html
│   ├── ManagePrices.html
│   ├── BookingStatuses.html
│   ├── MonthlySalesReport.html
│   ├── CustomerStatistics.html
│   ├── UpdateAdminPassword.html
│   └── UpdateUserPassword.html
├── static
│   ├── css
│   │   └── styles.css
│   ├── js
│   │   └── scripts.js
│   └── assets
├── src
│   ├── HT_Flask.py
│   └── dbfunc.py
├── requirements.txt
└── README.md
```

## Setup Instructions
1. **Clone the Repository**: 
   ```
   git clone <repository-url>
   cd horizon_travel
   ```

2. **Install Dependencies**: 
   ```
   pip install -r requirements.txt
   ```

3. **Run the Application**: 
   ```
   python src/HT_Flask.py
   ```

4. **Access the Admin Dashboard**: Open your web browser and navigate to `http://localhost:5003`.

## Technologies Used
- **Flask**: A lightweight WSGI web application framework for Python.
- **MySQL**: A relational database management system for storing user and booking data.
- **HTML/CSS/JavaScript**: For building the front-end of the application.

## Contribution
Contributions are welcome! Please feel free to submit a pull request or open an issue for any enhancements or bug fixes.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.



# Student Name: Omar Abdelatty
# Studenet ID:23077327