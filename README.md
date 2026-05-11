# SafeSphere - Emergency Location Tracking & Coordination

<div align="center">

**A full-stack emergency response and location tracking platform that connects users in distress with volunteers and administrators for rapid assistance.**

[![Django](https://img.shields.io/badge/Django-5.2.13-green.svg)](https://www.djangoproject.com/)
[![SQLite](https://img.shields.io/badge/SQLite-Database-brightgreen.svg)](https://www.sqlite.org/)
[![License](https://img.shields.io/badge/License-Educational-blue.svg)](#license)

</div>

---

## 🌟 Overview

SafeSphere is a dynamic, database-driven Django application designed to provide real-time geolocation tracking and SOS request management. The platform ensures seamless communication between users, volunteers, and admins through internal APIs, enabling quick and coordinated emergency responses.

## ✨ Key Features

- 🆘 **SOS Emergency Requests** - Quick triggering of SOS requests with real-time geolocation tracking.
- 📱 **SMS Integration** - Automated server-side SMS dispatch using the Fast2SMS API when location is shared.
- 🗺️ **Real-time Map Visualization** - Live tracking and map visualization for users and volunteers.
- 👥 **Volunteer System** - Dedicated dashboard for vetted volunteers to respond to SOS alerts.
- 🛡️ **Admin Dashboards** - Comprehensive management interfaces for SOS requests, user accounts, and volunteer vetting.

## 📸 Screenshots

### Login and Authentication

<img src="screenshots/Login_Page.png">

### User Dashboard & Emergency SOS

<img src="screenshots/User_Dashboard.png">
<img src="screenshots/User.SOS_Page.png">
<img src="screenshots/User.SafeZone_Map_Page.png">

### Volunteer Dashboard

<img src="screenshots/Volunteer_Dashboard.png">
<img src="screenshots/Volunteer.SOS_Detail_Page.png">

### Admin Dashboard & Safe Zones

<img src="screenshots/Admin_Dashboard.png">
<img src="screenshots/Admin.SafeZone_Page.png">

## 🛠️ Technology Stack

- **Frontend**: HTML5, Tailwind CSS, JavaScript (Geolocation APIs)
- **Backend**: Django 5.2.13, Python
- **Database**: SQLite3
- **Authentication**: Custom role-based authentication (User, Volunteer, Admin)
- **External APIs**: Fast2SMS (for SMS dispatch)

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- pip (Python package installer)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd SafeSphere
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   # Create a .env file and add your Fast2SMS API key and Django Secret Key
   # FAST2SMS_API_KEY=your_api_key_here
   # SECRET_KEY=your_django_secret_key
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser (for admin access)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Start the development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Open browser: http://localhost:8000

## 👥 User Roles

1. **General Users** - Trigger SOS requests, manage emergency contacts, and share real-time location.
2. **Volunteers** - Receive and respond to local SOS requests.
3. **Administrators** - Manage users, vet volunteers, handle alerts, and oversee safezones.

## 📁 Project Structure

```text
SafeSphere/
├── manage.py
├── safesphere/           # Main project settings and configurations
├── core/                 # Landing pages, authentication, and general views
├── user/                 # User dashboard, SOS triggering, and map visualization
├── volunteer/            # Volunteer dashboard and profile management
├── adminpanel/           # Admin dashboard, user management, and SOS request responses
└── templates/            # HTML templates organized by app
```

## 📄 License

This project is developed for **educational purposes**.

---

<div align="center">

**Engineered for safety. Built for humanity. 🌍**

</div>
