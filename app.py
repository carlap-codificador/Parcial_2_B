from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "clave_secreta_parcial"  # Clave necesaria para usar mensajes flash

#Creamos la base de datos
def init_db():
    conn=sqlite3.connect("tareas.db")
    c=conn.cursor()
    #tabla de usuarios
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    #tabla de tareas
    c.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed INTEGER DEFAULT 0,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()

init_db()

# Registro

@app.route("/register",methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("tareas.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        existing = c.fetchone()
        if existing:
            flash("El usuario ya existe", "error")
            return redirect(url_for("register"))
        c.execute("INSERT INTO users (username, password_hash) VALUES (?,?)",
                  (username, generate_password_hash(password)))
        conn.commit()
        conn.close()

        flash("Registro exitoso, inicia sesión", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("tareas.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        user = c.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect(url_for("dashboard"))
        else:
            flash("Usuario o contraseña incorrectos", "error")
    return render_template("login.html")
#logout
@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente", "info")
    return redirect(url_for("login"))

#Dashboard
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", usuario=session["username"])

#Lista de tareas
@app.route("/")
def index():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("tareas.db")
    c = conn.cursor()
    c.execute("SELECT * FROM tasks WHERE user_id=?", (session["user_id"],))
    tareas = c.fetchall()
    conn.close()
    return render_template("index.html", tareas=tareas)

#Nuevo
@app.route("/create", methods=["GET", "POST"])
def create():
    if "user_id" not in session:
        return redirect(url_for("login"))
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]

        conn = sqlite3.connect("tareas.db")
        c = conn.cursor()
        c.execute("INSERT INTO tasks (title, description, user_id) VALUES (?,?,?)",
                  (title, description, session["user_id"]))
        conn.commit()
        conn.close()
        return redirect(url_for("index"))
    return render_template("create.html")

#Editar
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = sqlite3.connect("tareas.db")
    c = conn.cursor()
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        completed = 1 if "completed" in request.form else 0
        c.execute("UPDATE tasks SET title=?, description=?, completed=? WHERE id=?",
                  (title, description, completed, id))
        conn.commit()
        conn.close()
        return redirect(url_for("index"))
    c.execute("SELECT * FROM tasks WHERE id=?", (id,))
    tarea = c.fetchone()
    conn.close()
    return render_template("edit.html", tarea=tarea)

#Eliminar
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("tareas.db")
    c = conn.cursor()
    c.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))
#marcar como completada
@app.route("/complete/<int:id>")
def complete(id):
    conn = sqlite3.connect("tareas.db")
    c = conn.cursor()
    c.execute("UPDATE tasks SET completed = 1 WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Tarea marcada como completada", "success")
    return redirect(url_for("index"))

if __name__=="__main__":
    app.run(debug=True)