import os
import psycopg

from pathlib import Path
from dotenv import load_dotenv


from psycopg.rows import dict_row
from psycopg.errors import UniqueViolation

from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS


# ==========================================
# 1. LOAD DATABASE CONFIGURATION
# ==========================================

load_dotenv(Path(__file__).with_name(".env"))

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:8000",
                "http://127.0.0.1:8000"
            ]
        }
    }
)


# ==========================================
# 2. DATABASE CONNECTION FUNCTION
# ==========================================

def get_db_connection():

    required_variables = [
        "DB_HOST",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD"
    ]

    missing = [
        key for key in required_variables
        if not os.getenv(key)
    ]

    if missing:
        raise RuntimeError(
            "Missing database configuration: "
            + ", ".join(missing)
        )

    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        row_factory=dict_row,
        sslmode=os.getenv("DB_SSLMODE", "require")
    )


# ==========================================
# 3. EMPLOYEE INPUT VALIDATION
# ==========================================

def validate_employee(data):

    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    required_fields = [
        "name",
        "email",
        "department",
        "role"
    ]

    for field in required_fields:

        if (
            not isinstance(data.get(field), str)
            or not data[field].strip()
        ):
            return f"{field} is required"

    email = data["email"].strip()

    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        return "Please provide a valid email address"

    return None


# ==========================================
# 4. HEALTH CHECK API
# ==========================================

@app.route("/api/health", methods=["GET"])
def health_check():

    try:
        with get_db_connection() as conn:
            conn.execute("SELECT 1")

        return jsonify({
            "status": "UP",
            "message": "Backend and PostgreSQL are running"
        }), 200

    except (psycopg.Error, RuntimeError):
        app.logger.exception("Database health check failed")

        return jsonify({
            "status": "DOWN",
            "message": "Database connection failed"
        }), 503


# ==========================================
# 5. GET ALL EMPLOYEES
# ==========================================

@app.route("/api/employees", methods=["GET"])
def get_employees():

    try:
        with get_db_connection() as conn:

            employees = conn.execute("""
                SELECT
                    employee_code AS id,
                    name,
                    email,
                    department,
                    role
                FROM employees
                ORDER BY employee_code
            """).fetchall()

        return jsonify({
            "message": "Employees retrieved successfully",
            "employees": employees
        }), 200

    except psycopg.Error:
        app.logger.exception("Unable to retrieve employees")

        return jsonify({
            "error": "Unable to retrieve employees"
        }), 500


# ==========================================
# 6. GET EMPLOYEE BY ID
# ==========================================

@app.route("/api/employees/<employee_id>", methods=["GET"])
def get_employee(employee_id):

    try:
        with get_db_connection() as conn:

            employee = conn.execute("""
                SELECT
                    employee_code AS id,
                    name,
                    email,
                    department,
                    role
                FROM employees
                WHERE employee_code = %s
            """, (employee_id,)).fetchone()

        if employee is None:
            return jsonify({
                "error": "Employee not found"
            }), 404

        return jsonify({
            "employee": employee
        }), 200

    except psycopg.Error:
        app.logger.exception("Unable to retrieve employee")

        return jsonify({
            "error": "Unable to retrieve employee"
        }), 500


# ==========================================
# 7. ADD NEW EMPLOYEE
# ==========================================

@app.route("/api/employees", methods=["POST"])
def add_employee():

    data = request.get_json(silent=True)

    error = validate_employee(data)

    if error:
        return jsonify({"error": error}), 400

    try:
        with get_db_connection() as conn:

            employee_code = conn.execute("""
                SELECT 'EMP' || nextval('employee_code_seq') AS id
            """).fetchone()["id"]

            employee = conn.execute("""
                INSERT INTO employees (
                    employee_code,
                    name,
                    email,
                    department,
                    role
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING
                    employee_code AS id,
                    name,
                    email,
                    department,
                    role
            """, (
                employee_code,
                data["name"].strip(),
                data["email"].strip().lower(),
                data["department"].strip(),
                data["role"].strip()
            )).fetchone()

        return jsonify({
            "message": "Employee created successfully",
            "employee": employee
        }), 201

    except UniqueViolation:
        return jsonify({
            "error": "Employee email already exists"
        }), 409

    except psycopg.Error:
        app.logger.exception("Unable to create employee")

        return jsonify({
            "error": "Unable to create employee"
        }), 500


# ==========================================
# 8. UPDATE EMPLOYEE
# ==========================================

@app.route("/api/employees/<employee_id>", methods=["PUT"])
def update_employee(employee_id):

    data = request.get_json(silent=True)

    error = validate_employee(data)

    if error:
        return jsonify({"error": error}), 400

    try:
        with get_db_connection() as conn:

            employee = conn.execute("""
                UPDATE employees
                SET
                    name = %s,
                    email = %s,
                    department = %s,
                    role = %s
                WHERE employee_code = %s
                RETURNING
                    employee_code AS id,
                    name,
                    email,
                    department,
                    role
            """, (
                data["name"].strip(),
                data["email"].strip().lower(),
                data["department"].strip(),
                data["role"].strip(),
                employee_id
            )).fetchone()

        if employee is None:
            return jsonify({
                "error": "Employee not found"
            }), 404

        return jsonify({
            "message": "Employee updated successfully",
            "employee": employee
        }), 200

    except UniqueViolation:
        return jsonify({
            "error": "Email already belongs to another employee"
        }), 409

    except psycopg.Error:
        app.logger.exception("Unable to update employee")

        return jsonify({
            "error": "Unable to update employee"
        }), 500


# ==========================================
# 9. DELETE EMPLOYEE
# ==========================================

@app.route("/api/employees/<employee_id>", methods=["DELETE"])
def delete_employee(employee_id):

    try:
        with get_db_connection() as conn:

            deleted_employee = conn.execute("""
                DELETE FROM employees
                WHERE employee_code = %s
                RETURNING employee_code
            """, (employee_id,)).fetchone()

        if deleted_employee is None:
            return jsonify({
                "error": "Employee not found"
            }), 404

        return jsonify({
            "message": "Employee deleted successfully",
            "employee_id": employee_id
        }), 200

    except psycopg.Error:
        app.logger.exception("Unable to delete employee")

        return jsonify({
            "error": "Unable to delete employee"
        }), 500


# ==========================================
# 10. START FLASK SERVER
# ==========================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )