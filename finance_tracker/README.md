# 💰 Finance Tracker API

A simple backend app that helps you track your income and expenses. Built with Python (FastAPI) and MySQL.

---

## 🤔 What does this app do?

- You can **register and login** with your email and password
- You can **add income and expense records** (like salary, rent, food, etc.)
- You can **view, update, and delete** your records
- You can see **reports** like your total balance, monthly summary, and spending by category
- Different users have different **roles** — admin, analyst, or viewer

---

## 👥 Who can do what?

| What you want to do         | viewer | analyst | admin |
|-----------------------------|--------|---------|-------|
| Register / Login            | ✅     | ✅      | ✅    |
| See your own records        | ✅     | ✅      | ✅    |
| See everyone's records      | ❌     | ❌      | ✅    |
| Add a new record            | ❌     | ✅      | ✅    |
| Edit a record               | ❌     | ✅      | ✅    |
| Delete your own record      | ✅     | ✅      | ✅    |
| Delete anyone's record      | ❌     | ❌      | ✅    |
| See reports and analytics   | ✅     | ✅      | ✅    |

---

## 🛠️ What you need installed first

Before running this app, make sure you have:

- **Python 3.11+** — the programming language
- **MySQL** — the database where data is saved
- **pip** — to install Python packages (comes with Python)

---

## 🚀 How to set it up (step by step)

### Step 1 — Download the project and go into the folder

```bash
cd finance_tracker
```

### Step 2 — Create a virtual environment (keeps things clean)

```bash
python -m venv venv
```

Then activate it:

- **Windows:** `venv\Scripts\activate`
- **Mac/Linux:** `source venv/bin/activate`

You'll know it worked when you see `(venv)` at the start of your terminal line.

### Step 3 — Install all required packages

```bash
pip install -r requirements.txt
```

This installs FastAPI, SQLAlchemy, PyMySQL, and everything else the app needs.

### Step 4 — Create the database in MySQL

Open MySQL (Workbench or terminal) and run:

```sql
CREATE DATABASE finance_db;
```

### Step 5 — Set your database password in config.py

Open `app/core/config.py` and find this line:

```python
DATABASE_URL: str = "mysql+pymysql://root:YourPassword@localhost:3306/finance_db"
```

Replace `YourPassword` with your actual MySQL password.

> ⚠️ **Important tip:** If your password has special characters like `@`, `#`, or `!`, use a simpler password without them (e.g. `Root1234`). Special characters can cause connection problems.

### Step 6 — Create the database tables

Run these two commands one by one:

```bash
alembic revision --autogenerate -m "init"
alembic upgrade head
```

The first command figures out what tables to create. The second one actually creates them in your MySQL database.

### Step 7 — Start the app

```bash
uvicorn app.main:app --reload
```

If everything worked, you'll see something like:

```
INFO: Uvicorn running on http://127.0.0.1:8000
```

### Step 8 — Open the API in your browser

Go to: **http://localhost:8000/docs**

You'll see a nice interactive page (Swagger UI) where you can test all the APIs without writing any code.

---

## 🧪 How to test the app (using the browser UI)

1. Go to **http://localhost:8000/docs**
2. Click **POST /api/v1/auth/register** → click "Try it out" → fill in your name, email, password → click Execute
3. Click **POST /api/v1/auth/login** → enter the same email and password → click Execute → **copy the `access_token` from the response**
4. Click the **Authorize 🔒** button at the top of the page → paste your token → click Authorize
5. Now you can use all the other endpoints!

---

## 📋 All Available APIs

### Login & Register

| Method | URL                      | What it does              |
|--------|--------------------------|---------------------------|
| POST   | /api/v1/auth/register    | Create a new account      |
| POST   | /api/v1/auth/login       | Login and get your token  |
| GET    | /api/v1/auth/me          | See your profile info     |

### Financial Records

| Method | URL                       | What it does                        |
|--------|---------------------------|-------------------------------------|
| POST   | /api/v1/records           | Add a new income or expense         |
| GET    | /api/v1/records           | Get your records (with filters)     |
| GET    | /api/v1/records/{id}      | Get one specific record             |
| PUT    | /api/v1/records/{id}      | Update a record                     |
| DELETE | /api/v1/records/{id}      | Delete a record                     |

**You can filter records with these URL options:**
- `?type=income` or `?type=expense`
- `?category=food` (searches by category name)
- `?start_date=2026-01-01&end_date=2026-03-31`
- `?search=rent` (searches notes and category)
- `?page=1&page_size=10` (for pagination)

### Reports & Analytics

| Method | URL                           | What it shows                        |
|--------|-------------------------------|--------------------------------------|
| GET    | /api/v1/analytics/summary     | Total income, expenses, and balance  |
| GET    | /api/v1/analytics/monthly     | Income vs expenses month by month    |
| GET    | /api/v1/analytics/categories  | How much spent/earned per category   |
| GET    | /api/v1/analytics/recent      | Your most recent 10 transactions     |

---

## 📝 Example: Adding an income record

After logging in and getting your token, send this:

```json
{
  "amount": 5000,
  "type": "income",
  "category": "salary",
  "date": "2026-04-01",
  "notes": "April salary"
}
```

## 📝 Example: Adding an expense record

```json
{
  "amount": 1200,
  "type": "expense",
  "category": "rent",
  "date": "2026-04-02",
  "notes": "Monthly rent payment"
}
```

---

## 🗂️ Project Folder Explained

```
finance_tracker/
├── app/
│   ├── main.py              ← Starts the app, connects everything together
│   ├── core/
│   │   ├── config.py        ← App settings like DB URL and secret key
│   │   └── security.py      ← Handles passwords and login tokens (JWT)
│   ├── db/
│   │   └── session.py       ← Connects to MySQL database
│   ├── models/              ← Defines database tables (User, FinancialRecord)
│   ├── schemas/             ← Defines what data looks like in requests/responses
│   ├── api/routes/          ← The actual API endpoints (auth, records, analytics)
│   ├── services/            ← Business logic (the real code that does the work)
│   └── utils/               ← Helper code (like checking who's logged in)
├── alembic/                 ← Database migration files
├── alembic.ini              ← Alembic settings
└── requirements.txt         ← List of Python packages needed
```

---

## ❗ Common Problems and Fixes

**"Access denied for user root"**
→ Wrong password in `config.py`. Double-check your MySQL password.

**"Can't connect to MySQL server"**
→ MySQL is not running. Open MySQL Workbench or start the MySQL service.

**"No config file alembic.ini found"**
→ You're in the wrong folder. Make sure you're inside the `finance_tracker` folder when running commands.

**"Password cannot be longer than 72 bytes"**
→ Your password has special characters that are being encoded wrongly. Use a simple password like `Root1234` (no `@`, `#`, `!` etc.) and update it in `config.py`.

**App starts but register/login gives 500 error**
→ You forgot to run the migrations. Run `alembic upgrade head` first.

---

## 🧰 Tech Used

| Tool            | What it does                                    |
|-----------------|-------------------------------------------------|
| FastAPI         | The web framework — handles all API requests    |
| MySQL           | The database — stores all your data             |
| PyMySQL         | Connects Python to MySQL                        |
| SQLAlchemy      | Makes it easy to work with the database in Python|
| Alembic         | Creates and updates database tables automatically|
| Pydantic        | Checks that the data you send is valid          |
| JWT (Jose)      | Handles login tokens securely                   |
| Bcrypt          | Hashes (scrambles) passwords so they're safe    |