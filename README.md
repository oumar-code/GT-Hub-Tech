# Full-Stack To-Do List Web Application

A clean, responsive, and secure multi-tenant To-Do List web application built with **Python (FastAPI)**, **Auth0**, **PostgreSQL**, and deployed on **Vercel** with full HTTPS enforcement.

---

## 🚀 Live Demo &amp; Repository

* **Live Public URL:** `https://your-vercel-app-url.vercel.app`
* **GitHub Repository:** `https://github.com/your-username/todo-app`

---

## 🔑 Test Account for Reviewers

Judges and reviewers can test the live application immediately using the pre-configured test account below:

* **Email:** `judge@example.com`
* **Password:** `TestPassword123!`

*This account comes pre-populated with active lists containing a mix of open and completed items.*

---

## 🛠️ Tech Stack &amp; Infrastructure

| Component                | Technology                                         | Description                                                                                                     |
| ------------------------ | -------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| **Backend Framework**    | **Python 3.11+ / FastAPI**                         | High-performance asynchronous API web framework with built-in Pydantic validation and OpenAPI docs.             |
| **Authentication**       | **Auth0**                                          | Managed OAuth2 / OIDC authentication service handling user sign-up, login, password security, and JWT issuance. |
| **Database &amp; ORM**       | **PostgreSQL (Neon / Supabase)** \+ **SQLAlchemy** | Hosted serverless relational database with SQLAlchemy ORM for strict multi-tenant schema isolation.             |
| **Frontend UI**          | **HTML5 / Tailwind CSS / Vanilla JS**              | Fully responsive, lightweight single-page interface with real-time UI state updates and visual feedback.        |
| **Hosting &amp; Deployment** | **Vercel**                                         | Serverless hosting infrastructure with automatic SSL/HTTPS certificate management and CI/CD deployment.         |

---

## ✨ Features Implemented

### 1\. 🔐 Authentication &amp; Session Management

* **Managed Auth0 Integration:** Sign-up, login, and logout handled via secure Auth0 Universal Login / API JWTs.
* **Session Persistence:** Access and ID tokens stored securely to maintain user sessions across browser refreshes.
* **Route Protection:** Unauthenticated visitors are automatically redirected to the login/signup screen.
* **Error Handling:** Granular error messaging for invalid credentials, duplicate account registrations, and empty fields.

### 2\. 📋 List Management (User-Isolated)

* **Create &amp; Rename:** Users can create custom lists and rename existing ones inline.
* **Delete with Confirmation:** Deleting a list requires an explicit user confirmation modal to prevent accidental data loss.
* **Strict Data Scoping:** Each user sees exclusively their own lists, enforced at the database query level using the Auth0 `sub` claim.

### 3\. ✅ Task &amp; Item Operations

* **Add &amp; Edit Items:** Add new tasks to specific lists and edit item titles.
* **Completion Toggling:** Mark items as completed or restore them to open status.
* **Visual Distinction:** Completed items feature strikethrough styling and distinct opacity visual cues.
* **Deletion:** Individual task items can be deleted instantly.
* **Open Item Counter:** Dynamic visual badge displaying the real-time count of open items per list.

### 4\. 🛡️ Security &amp; Multi-Tenant Data Protection

* **Zero Plain-Text Passwords:** Passwords managed by Auth0 with industry-standard bcrypt hashing.
* **JWT Middleware Verification:** Every API endpoint validates the incoming Auth0 Bearer token signature and issuer.
* **Tenant Data Isolation:** Authorization checks ensure users cannot read, modify, or delete lists/items belonging to other users, even by directly manipulating URLs or API payloads.
* **Environment Secrets:** Secrets, API keys, and database strings kept strictly out of Git via environment variables.

---

## 📁 Repository Directory Structure

```
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point &amp; route registration
│   ├── config.py            # Environment settings and Auth0 configuration
│   ├── database.py          # SQLAlchemy DB engine and session management
│   ├── models.py            # Database models (User, List, Item)
│   ├── schemas.py           # Pydantic request/response validation schemas
│   ├── auth.py              # Auth0 JWT verification middleware &amp; helpers
│   ├── crud.py              # Database CRUD operations with tenant filtering
│   └── routers/
│       ├── auth_router.py   # Auth login/callback &amp; token management
│       ├── lists_router.py  # List CRUD endpoints
│       └── items_router.py  # Item CRUD endpoints
├── static/
│   ├── index.html           # Single Page Application HTML layout
│   ├── css/
│   │   └── style.css        # Tailwind styles &amp; UI customizations
│   └── js/
│       ├── auth.js          # Auth0 client logic &amp; session management
│       └── app.js           # SPA UI state management &amp; API fetch calls
├── requirements.txt         # Python package dependencies
├── vercel.json              # Vercel serverless deployment configuration
├── .env.example             # Template for required environment variables
└── README.md                # Project documentation

```

---

## 💻 Local Development Setup

Follow these steps to run the application locally on your developer machine.

### Prerequisites

* **Python 3.10+** installed
* **Git**
* An **Auth0** tenant account (free tier)
* A **PostgreSQL** database (local or hosted via Neon/Supabase)

### 1\. Clone the Repository

```
git clone https://github.com/your-username/todo-app.git
cd todo-app

```

### 2\. Set Up Virtual Environment

```
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

```

### 3\. Install Dependencies

```
pip install -r requirements.txt

```

### 4\. Configure Environment Variables

Create a `.env` file in the root directory by copying `.env.example`:

```
cp .env.example .env

```

Update `.env` with your Auth0 and database parameters:

```
# Application Config
SECRET_KEY=your_random_super_secret_key
ENVIRONMENT=development

# Database Connection
DATABASE_URL=postgresql://user:password@localhost:5432/tododb

# Auth0 Configuration
AUTH0_DOMAIN=your-tenant.auth0.com
AUTH0_API_AUDIENCE=https://todo-api.example.com
AUTH0_CLIENT_ID=your_auth0_client_id
AUTH0_CLIENT_SECRET=your_auth0_client_secret

```

### 5\. Initialize Database &amp; Run Server

```
# Start local FastAPI server with hot reloading
uvicorn app.main:app --reload --port 8000

```

Open your browser and navigate to `http://localhost:8000` to run the application.

---

## ☁️ Deployment on Vercel

1. Push your repository to GitHub.
2. Log in to [Vercel](https://www.google.com/url?sa=E&amp;q=https%3A%2F%2Fvercel.com) and click **Add New Project**.
3. Import your GitHub repository.
4. Set the build and environment settings:  
  * **Framework Preset:** Other / FastAPI
  * Add all environment variables listed in `.env.example` under **Environment Variables**.
5. Click **Deploy**. Vercel will generate an official HTTPS public URL.

---

## 🔍 Known Issues &amp; Future Enhancements

* **Known Issues:** None currently identified.
* **Planned Stretch Goals:**  
  * Drag-and-drop task reordering.
  * Due date reminders with visual indicators for overdue items.
  * Multi-user list sharing with read/write permissions.
  * Native dark mode toggle.
