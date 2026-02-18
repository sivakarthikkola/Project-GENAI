# ⚡ GenAI Diagrams — Code ↔ Diagram Transformation

> **Transform code into UML diagrams and vice-versa instantly using Generative AI.**

![Project Status](https://img.shields.io/badge/Status-Active-success)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Django](https://img.shields.io/badge/Django-5.0-green)
![Gemini AI](https://img.shields.io/badge/AI-Google%20Gemini-orange)

## 📖 Overview

**GenAI Diagrams** is a powerful tool designed for developers and architects to streamline documentation. It leverages **Google's Gemini 2.0 Flash** model to understand complex logic and visualize it as PlantUML diagrams, or take existing diagrams and generate production-ready code.

Designed with a **professional, modern UI/UX**, it features secure authentication, project history, and a robust admin dashboard.

---

## ✨ Key Features

### 🤖 AI-Powered Transformation
- **Code to Diagram:** Paste Python, Java, C++, or any code to generate Class, Sequence, or Flowchart diagrams.
- **Diagram to Code:** Upload a PlantUML file or describe a system architecture to generate starter code.

### 🔐 Enterprise-Grade Security
- **Secure Auth:** User registration with **Bcrypt password hashing**.
- **Validation:** Server-side validation for emails, phone numbers (Indian format), and password strength.
- **Account Protection:** Auto-activation and secure session management.

### 🛠️ Tech Stack
- **Backend:** Django 5 (Python)
- **Database:**
  - *Development:* SQL Server Express 2025 (`karthikdb`)
  - *Production:* PostgreSQL (Render)
- **AI Engine:** Google Gemini 2.0 Flash
- **Frontend:** HTML5, CSS3, JavaScript (Modern Dark/Light UI)
- **Infrastructure:** WhiteNoise, Gunicorn, Docker-ready

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.10+
- SQL Server Express (for local dev) OR PostgreSQL
- Google Gemini API Key

### 1. Clone the Repository
```bash
git clone https://github.com/sivakarthikkola/Project-GENAI.git
cd Project-GENAI
```

### 2. Create Virtual Environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
Create a `.env` file in the root directory:
```env
# AI Configuration
GOOGLE_API_KEY=your_gemini_api_key

# Database (SQL Server Local or Postgres)
DB_NAME=karthikdb
DB_HOST=localhost\SQLEXPRESS
# Admin Creds
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your_secure_password

# Django Security
SECRET_KEY=your_secret_key
DEBUG=True
```

### 5. Run Migrations & Server
```bash
python manage.py migrate
python manage.py runserver
```

Visit `http://127.0.0.1:8000` to see the app!

---

## 📂 Project Structure

```
Project-GENAI/
├── Generative_AI/      # Main Django project settings
├── users/              # User management & Ops
├── admins/             # Admin dashboard
├── templates/          # HTML Templates
├── static/             # CSS/JS assets (collected via Whitenoise)
├── manage.py           # Django CLI
├── requirements.txt    # Dependencies
├── build.sh            # Render Deployment Script
└── web.config          # IIS Configuration (Optional)
```

---

## 🤝 Contributing

Contributions are welcome! Please fork the repository and submit a pull request.

## 📄 License

This project is licensed under the MIT License.

---
*Built with ❤️ by Siva Karthik*
