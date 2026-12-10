

import os
import time
from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)


def get_connection():
    for attempt in range(30):
        try:
            return mysql.connector.connect(
                host=os.getenv("DB_HOST", "db"),
                user=os.getenv("DB_USER", "student"),
                password=os.getenv("DB_PASSWORD", "student123"),
                database=os.getenv("DB_NAME", "studentdb")
            )
        except mysql.connector.Error:
            if attempt == 29:
                raise
            time.sleep(2)


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(150) NOT NULL
        )
    """)
    connection.commit()
    cursor.close()
    connection.close()


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]

        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO students (name, email) VALUES (%s, %s)",
            (name, email)
        )
        connection.commit()
        cursor.close()
        connection.close()
        return redirect(url_for("home"))

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    students = cursor.fetchall()
    cursor.close()
    connection.close()

    return render_template("index.html", students=students)


@app.route("/health")
def health():
    return "Application is running", 200


if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)
