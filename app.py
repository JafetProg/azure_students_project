import os
from flask import Flask, render_template, request, redirect
from dotenv import load_dotenv
import pyodbc

# Cargar variables de entorno desde un archivo .env (si se usa)
load_dotenv()

app = Flask(__name__)

# Variables de entorno
server = os.getenv("SQL_SERVER")
database = os.getenv("SQL_DATABASE")
username = os.getenv("SQL_USERNAME")
password = os.getenv("SQL_PASSWORD")

driver = "{ODBC Driver 17 for SQL Server}"

def get_connection():
    # Crear y devolver una conexion a la base de datos
    connection_string = (
        f"DRIVER={driver};"
        f"SERVER={server},1433;"
        f"DATABASE={database};"
        f"UID={username};"
        f"PWD={password};"
        "Encrypt=yes;"
        "TrustServerCertificate=no;"
        "Connection Timeout=30;"
    )
    return pyodbc.connect(connection_string)

# Rutas
@app.route("/")
def index():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM dbo.Estudiantes")
        students = cursor.fetchall()
        conn.close()
        return render_template("index.html", students=students)
    except Exception as e:
        return f"Error de base de datos: {str(e)}", 500

@app.route("/add", methods=["POST"])
def add_student():
    try:
        nombre = request.form.get("nombre")
        edad = request.form.get("edad")
        carrera = request.form.get("carrera")

        if nombre and edad and carrera:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO dbo.Estudiantes (nombre, edad, carrera) VALUES (?, ?, ?)",
                (nombre, edad, carrera)
            )
            conn.commit()
            conn.close()
    except Exception as e:
        return f"Error al agregar estudiante: {str(e)}", 500

    return redirect("/")

@app.route("/delete/<int:student_id>")
def delete_student(student_id):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM dbo.Estudiantes WHERE ID = ?",
            (student_id,)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        return f"Error al eliminar estudiante: {str(e)}", 500

    return redirect("/")

# Ejecutar la app usando el puerto de Azure
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)