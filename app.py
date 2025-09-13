from flask import Flask, render_template, request, redirect, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "your_secret_key"

# Database Connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345",
    database="user_db"
)
cursor = conn.cursor(dictionary=True)


# Home Route
@app.route('/')
def home():
    if 'user' in session:
        return redirect('/dashboard')
    return redirect('/login')


# Signup Route
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        contact = request.form['contact']
        salary = request.form['salary']

        try:
            cursor.execute("INSERT INTO employees (name, email, password, contact, salary) VALUES (%s, %s, %s, %s, %s)",
                           (name, email, password, contact, salary))
            conn.commit()
            flash("Signup Successful! Please login.", "success")
            return redirect('/login')
        except:
            flash("Email already exists!", "danger")
            return redirect('/signup')

    return render_template('signup.html')


# Login Route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        cursor.execute("SELECT * FROM employees WHERE email=%s", (email,))
        user = cursor.fetchone()

        if user and check_password_hash(user['password'], password):
            session['user'] = user['name']
            session['email'] = user['email']
            flash("Login Successful!", "success")
            return redirect('/dashboard')
        else:
            flash("Invalid Email or Password", "danger")
            return redirect('/login')

    return render_template('login.html')


# Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')
    return render_template('dashboard.html', user=session)


# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully!", "info")
    return redirect('/login')


if __name__ == "__main__":
    app.run(debug=True)
