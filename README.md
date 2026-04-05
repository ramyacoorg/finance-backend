# Finance Data Processing and Access Control Backend

This is my backend project built for a finance dashboard system. 
It manages financial records and controls what each user can 
do based on their role.

## What I Used
- Python + FastAPI (for building the API)
- SQLite (simple database, stored as a local file)
- SQLAlchemy (to interact with the database)
- Pydantic (to validate incoming data)

## How I Structured the Project
finance_backend/
├── apis/
│   ├── users.py       → handles user management
│   ├── records.py     → handles financial records
│   └── dashboard.py   → handles summary and analytics
├── auth.py            → role checking logic
├── database.py        → database connection setup
├── model.py           → database table definitions
├── schemas.py         → data validation shapes
├── main.py            → starts the application
└── README.md

## How to Run This Project

Step 1 - Go into the project folder
cd finance_backend

Step 2 - Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

Step 3 - Install required packages
pip install fastapi uvicorn sqlalchemy pydantic

Step 4 - Create the first admin user
python create_admin.py

Step 5 - Start the server
uvicorn main:app --reload

Step 6 - Open API documentation in browser
http://127.0.0.1:8000/docs

## Who Can Do What

| Action          | Viewer | Analyst | Admin |
|-----------------|--------|---------|-------|
| View dashboard  | ✅     | ✅      | ✅    |
| View records    | ❌     | ✅      | ✅    |
| Create records  | ❌     | ❌      | ✅    |
| Update records  | ❌     | ❌      | ✅    |
| Delete records  | ❌     | ❌      | ✅    |
| Manage users    | ❌     | ❌      | ✅    |

## API Endpoints

### User APIs
- POST /users/login → Login
- POST /users/ → Create new user (Admin only)
- GET /users/all → List all users (Admin only)
- GET /users/{id} → View a specific user
- PUT /users/{id} → Update user role or status (Admin only)
- DELETE /users/{id} → Remove a user (Admin only)

### Financial Record APIs
- POST /records/ → Add new record (Admin only)
- GET /records/ → View all records with filters (Analyst+)
- GET /records/{id} → View one record (Analyst+)
- PUT /records/{id} → Edit a record (Admin only)
- DELETE /records/{id} → Delete a record (Admin only)

### Dashboard APIs
- GET /dashboard/summary → Total income, expenses, net balance
- GET /dashboard/category-totals → Breakdown by category
- GET /dashboard/recent-activity → Last 10 transactions
- GET /dashboard/monthly-trends → Month wise income vs expense
- GET /dashboard/ratio → Expense percentage of income

## Assumptions I Made
- I used x-user-id in the request header to identify 
  the logged in user (simple approach without JWT tokens)
- Passwords are stored as plain text for now 
  (bcrypt hashing can be added later)
- SQLite is used for simplicity, can be swapped with 
  PostgreSQL for production
- First admin user is created by running create_admin.py

## My Design Decisions
- Viewers can only see dashboard summaries, not raw records
- Only admins can create or modify financial data
- Analysts can read records and access all analytics
- All input is validated using Pydantic before saving to database