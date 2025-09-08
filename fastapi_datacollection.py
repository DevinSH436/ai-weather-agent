from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
import psycopg2
import pandas as pd

# Initialize FastAPI
app = FastAPI()

# Database connection details
DB_NAME = "mydatabase"
DB_USER = "postgres"
DB_PASSWORD = "postgres"   # <-- update if needed
DB_HOST = "localhost"
DB_PORT = "5432"

def get_connection():
    """Create a new database connection."""
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )

@app.get("/")
def read_root():
    return {"message": "Hello, FastAPI is running!"}

# ✅ Show registration form
@app.get("/register", response_class=HTMLResponse)
def show_form():
    return """
    <h2>User Registration</h2>
    <form action="/register" method="post">
        <label>Name:</label><input type="text" name="name"><br><br>
        <label>Email:</label><input type="email" name="email"><br><br>
        <label>City:</label><input type="text" name="city"><br><br>
        <button type="submit">Register</button>
    </form>
    """

# ✅ Handle registration POST request
@app.post("/register")
def register_user(name: str = Form(...), email: str = Form(...), city: str = Form(...)):
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (name, email, city) VALUES (%s, %s, %s);",
            (name, email, city)
        )
        conn.commit()
        cur.close()
        conn.close()
        return {"message": "User registered successfully!"}
    except Exception as e:
        return {"error": str(e)}

# ✅ Fetch all users
@app.get("/users")
def get_users():
    try:
        conn = get_connection()
        df = pd.read_sql("SELECT * FROM users;", conn)
        conn.close()
        return df.to_dict(orient="records")
    except Exception as e:
        return {"error": str(e)}

