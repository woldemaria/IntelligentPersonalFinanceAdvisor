# Intelligent Personal Finance Advisor

**An AI-powered personal finance management platform that helps users understand, manage, analyze, and improve their financial decisions.**

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-FastAPI-blue?logo=python](https://img.shields.io/badge/Python-FastAPI-blue?logo=python)" alt="Python"/>   \<img src="[https://img.shields.io/badge/Frontend-React%20%2B%20Vite-61DAFB?logo=react](https://img.shields.io/badge/Frontend-React%20%2B%20Vite-61DAFB?logo=react)" alt="React"/>   \<img src="[https://img.shields.io/badge/AI-Google%20Gemini-4285F4?logo=google](https://img.shields.io/badge/AI-Google%20Gemini-4285F4?logo=google)" alt="Gemini"/>   \<img src="[https://img.shields.io/badge/Database-SQLite%20%7C%20PostgreSQL-336791?logo=postgresql](https://img.shields.io/badge/Database-SQLite%20%7C%20PostgreSQL-336791?logo=postgresql)" alt="Database"/>   \<img src="[https://img.shields.io/badge/Status-Development-orange](https://img.shields.io/badge/Status-Development-orange)" alt="Development"/> \</p>

## Live Application

- **Frontend:** [https://intelligentpersonalfinanceadvisor.abiwoldemary.workers.dev/](https://intelligentpersonalfinanceadvisor.abiwoldemary.workers.dev/)
- **Backend API:** Render deployment URL to be added.
- **API Documentation:** Available at `/docs` when the backend is deployed.
- **GitHub Repository:** [https://github.com/woldemaria/IntelligentPersonalFinanceAdvisor](https://github.com/woldemaria/IntelligentPersonalFinanceAdvisor)

## Table of Contents

- [Overview](#overview)
- [Project Objectives](#project-objectives)
- [Key Features](#key-features)
- [AI and Intelligent Components](#ai-and-intelligent-components)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Environment Configuration](#environment-configuration)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Deployment](#deployment)
- [Security](#security)
- [Future Improvements](#future-improvements)
- [License](#license)

## Overview

The Intelligent Personal Finance Advisor is a full-stack financial management application designed to help individuals make informed financial decisions using artificial intelligence.

The platform combines traditional personal finance management with intelligent analytical capabilities, AI-powered financial assistance, predictive analysis, and optimization techniques.

It provides users with tools to manage their income, expenses, budgets, savings, debts, and financial goals while receiving personalized insights and recommendations.

The system uses Google Gemini for conversational financial assistance and integrates machine learning and intelligent search techniques for financial analysis.

## Project Objectives

1. Help individuals manage personal finances efficiently.
2. Analyze income, expenses, savings, and debt.
3. Provide intelligent financial recommendations.
4. Predict future spending patterns.
5. Detect unusual financial activities.
6. Support financial planning and budgeting.
7. Improve financial awareness through AI-powered assistance.

## Key Features

### 1. User Authentication

- User registration and login.
- Password hashing.
- JWT-based authentication.
- Protected API endpoints.

### 2. Financial Management

- Income and expense tracking.
- Transaction management.
- Category management.
- Budget creation and monitoring.
- Savings goal management.
- Debt management.

### 3. Intelligent Financial Analytics

- Financial health analysis.
- Income and expense analysis.
- Budget performance analysis.
- Financial recommendation history.
- Spending pattern analysis.

### 4. AI Financial Assistant

- Conversational financial assistance.
- Google Gemini integration.
- Financial question answering.
- Context-aware conversations.
- Chat history and chatbot memory.

### 5. Spending Prediction

- Machine learning-based spending analysis.
- Spending trend analysis.
- Predictive financial insights.

### 6. Anomaly Detection

- Detection of unusual spending patterns.
- Identification of potentially abnormal financial activities.

### 7. Intelligent Optimization

- A\* search algorithm.
- Uniform Cost Search.
- Budget optimization.
- Intelligent financial planning support.

### 8. Financial Health and Recommendations

- Financial health assessment.
- Personalized recommendations.
- Financial history tracking.
- Savings and debt management insights.

### 9. Recurring Transactions

- Recurring transaction management.
- Scheduled transaction processing.
- Background scheduling with APScheduler.

### 10. Notifications and Reports

- Financial notifications.
- Financial reports.
- Transaction and budget summaries.
- Financial activity history.

## AI and Intelligent Components

The project integrates multiple intelligent technologies:

| Component                   | Technology / Approach         |
| --------------------------- | ----------------------------- |
| Conversational AI           | Google Gemini                 |
| Natural Language Processing | Custom NLP preprocessing      |
| Spending Prediction         | Scikit-learn                  |
| Anomaly Detection           | Machine Learning              |
| Intelligent Search          | A\* Search                    |
| Cost-Based Search           | Uniform Cost Search           |
| Budget Optimization         | Optimization algorithms       |
| Financial Health            | Rule-based financial analysis |
| Chatbot Memory              | Persistent database storage   |

## Technology Stack

### Backend

- Python
- FastAPI
- SQLAlchemy
- Pydantic
- PyJWT
- Google GenAI SDK
- Scikit-learn
- Pandas
- NumPy
- APScheduler

### Frontend

- React
- Vite
- JavaScript
- Axios
- React Router
- Recharts
- Lucide React

### Database

- SQLite for local development.
- PostgreSQL through Supabase for production deployment.

### Deployment

- Cloudflare Pages / Workers for frontend hosting.
- Render for backend hosting.
- Supabase for PostgreSQL database hosting.
- GitHub for source code management.

## System Architecture

```text
                  USER
                   |
                   v
           REACT FRONTEND
             (Vite)
                   |
             HTTPS / REST
                   |
                   v
             FASTAPI BACKEND
                   |
       +-----------+-----------+
       |           |           |
       v           v           v
   AI MODULES   SERVICES    API ROUTES
       |           |           |
       +-----------+-----------+
                   |
                   v
             SQLALCHEMY ORM
                   |
                   v
           POSTGRESQL / SQLITE
                   |
                   v
             USER FINANCIAL DATA
```

## Project Structure

```text
Intelligent_Finance_Advisor/
│
├── backend/
│   ├── app/
│   │   ├── ai/
│   │   │   ├── anomaly_detection/
│   │   │   ├── chatbot/
│   │   │   ├── financial_health/
│   │   │   ├── knowledge/
│   │   │   ├── optimization/
│   │   │   └── spending_prediction/
│   │   │
│   │   ├── api/
│   │   │   └── v1/
│   │   ├── core/
│   │   ├── database/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   │
│   ├── requirements.txt
│   ├── .env.example
│   └── app/main.py
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── assets/
│   │
│   ├── public/
│   ├── package.json
│   ├── vite.config.js
│   └── .env.example
│
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

Install the following:

- Python 3.10 or newer.
- Node.js and npm.
- Git.
- A Google Gemini API key for AI functionality.

### 1. Clone the Repository

```bash
git clone https://github.com/woldemaria/IntelligentPersonalFinanceAdvisor.git

cd IntelligentPersonalFinanceAdvisor
```

### 2. Backend Setup

```bash
cd backend

python -m venv .venv
```

Activate the virtual environment.

Linux / macOS:

```bash
source .venv/bin/activate
```

Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Backend Environment

Create your local environment file:

```bash
cp .env.example .env
```

Edit `.env` and provide the required configuration values.

Do not commit `.env` to GitHub.

### 4. Frontend Setup

Open another terminal:

```bash
cd frontend

npm install
```

Create the frontend environment file:

```bash
cp .env.example .env
```

Configure the API base URL for local development:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## Environment Configuration

### Backend Environment Variables

| Variable                      | Description              |
| ----------------------------- | ------------------------ |
| `APP_NAME`                    | Application name         |
| `APP_VERSION`                 | Application version      |
| `DEBUG`                       | Debug mode               |
| `ENVIRONMENT`                 | Application environment  |
| `DATABASE_URL`                | Database connection URL  |
| `GEMINI_API_KEY`              | Google Gemini API key    |
| `GEMINI_MODEL`                | Gemini model name        |
| `JWT_SECRET_KEY`              | JWT signing secret       |
| `ALGORITHM`                   | JWT algorithm            |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token expiration  |
| `REFRESH_TOKEN_EXPIRE_DAYS`   | Refresh token expiration |
| `FRONTEND_URL`                | Allowed frontend origin  |
| `DEFAULT_CURRENCY`            | Default currency         |
| `DEFAULT_LANGUAGE`            | Default language         |

Example local configuration:

```env
APP_NAME="Intelligent Personal Finance Advisor"
APP_VERSION=1.0.0
DEBUG=True
ENVIRONMENT=development

DATABASE_URL=sqlite:///./finance_advisor.db

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash

JWT_SECRET_KEY=your_secure_random_secret
ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

FRONTEND_URL=http://localhost:5173

DEFAULT_CURRENCY=ETB
DEFAULT_LANGUAGE=en
```

Use a strong secret for production. Never publish real credentials.

### Frontend Environment Variables

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_APP_NAME="Intelligent Finance Advisor"
```

## Running the Application

### Start the Backend

```bash
cd backend

source .venv/bin/activate

uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend address:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

### Start the Frontend

Open another terminal:

```bash
cd frontend

npm run dev
```

Frontend address:

```text
http://localhost:5173
```

## API Documentation

The backend provides REST API endpoints organized under:

```text
/api/v1
```

Main API areas include:

| API Area         | Functionality                      |
| ---------------- | ---------------------------------- |
| Authentication   | Registration, login, user profile  |
| Transactions     | Financial transaction management   |
| Budgets          | Budget management                  |
| Savings          | Savings goal management            |
| Debts            | Debt management                    |
| Chatbot          | AI financial conversations         |
| Predictions      | Spending predictions               |
| Financial Health | Financial assessment               |
| Optimization     | Intelligent financial optimization |
| Reports          | Financial reporting                |
| Notifications    | User notifications                 |
| Categories       | Financial categories               |

Interactive API documentation is available through FastAPI Swagger UI at `/docs`.

## Deployment

### Frontend — Cloudflare

The frontend is hosted using Cloudflare.

Current frontend preview:

[https://intelligentpersonalfinanceadvisor.abiwoldemary.workers.dev/](https://intelligentpersonalfinanceadvisor.abiwoldemary.workers.dev/)

Build settings:

```text
Root directory: frontend
Build command: npm run build
Output directory: dist
```

Production frontend environment variable:

```env
VITE_API_BASE_URL=https://YOUR-BACKEND-DOMAIN/api/v1
```

### Backend — Render

Recommended service configuration:

```text
Root directory: backend
Build command: pip install -r requirements.txt
Start command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Configure production secrets and environment variables through the Render dashboard.

### Database — Supabase

Supabase PostgreSQL is the planned production database.

The PostgreSQL connection string must be configured privately as the backend's `DATABASE_URL`.

Before switching production traffic, initialize the production schema and migrate existing records with foreign-key relationships preserved.

## Security

The project uses:

- Password hashing.
- JWT-based authentication.
- Protected API routes.
- Environment-based configuration.
- Production configuration validation.
- CORS configuration.

**Important:** Never commit API keys, database credentials, JWT secrets, user passwords, or production database files to the repository.

## Future Improvements

Potential future enhancements include:

- Real-time financial analytics.
- WebSocket-based live dashboard updates.
- Advanced financial forecasting.
- More sophisticated anomaly detection.
- Additional financial optimization algorithms.
- Improved personalized financial recommendations.
- Enhanced mobile responsiveness.
- Comprehensive automated testing.

## License

A license has not yet been specified. Add a `LICENSE` file to the repository before distributing the project as open-source software.

## Acknowledgements

- Google Gemini for generative AI capabilities.
- FastAPI for backend development.
- React and Vite for frontend development.
- SQLAlchemy for database integration.
- Scikit-learn for machine learning.
- Supabase, Render, and Cloudflare for deployment infrastructure.

---

**Intelligent Personal Finance Advisor**

*Making personal financial management smarter through artificial intelligence.*
