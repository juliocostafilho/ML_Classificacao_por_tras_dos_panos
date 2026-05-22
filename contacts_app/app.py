import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "contacts-app-secret-key"
DB_PATH = "contacts.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                address TEXT,
                birthday TEXT
            )
        """)


@app.route("/")
def index():
    query = request.args.get("q", "").strip()
    with get_db() as conn:
        if query:
            contacts = conn.execute(
                "SELECT * FROM contacts WHERE name LIKE ? OR phone LIKE ? OR email LIKE ? ORDER BY name",
                (f"%{query}%", f"%{query}%", f"%{query}%"),
            ).fetchall()
        else:
            contacts = conn.execute("SELECT * FROM contacts ORDER BY name").fetchall()
    return render_template("index.html", contacts=contacts, query=query)


@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        name = request.form["name"].strip()
        if not name:
            flash("O nome é obrigatório.", "error")
            return render_template("form.html", contact=None, action="Adicionar")
        with get_db() as conn:
            conn.execute(
                "INSERT INTO contacts (name, phone, email, address, birthday) VALUES (?, ?, ?, ?, ?)",
                (
                    name,
                    request.form["phone"].strip(),
                    request.form["email"].strip(),
                    request.form["address"].strip(),
                    request.form["birthday"].strip(),
                ),
            )
        flash(f'Contato "{name}" adicionado com sucesso!', "success")
        return redirect(url_for("index"))
    return render_template("form.html", contact=None, action="Adicionar")


@app.route("/edit/<int:contact_id>", methods=["GET", "POST"])
def edit(contact_id):
    with get_db() as conn:
        contact = conn.execute("SELECT * FROM contacts WHERE id = ?", (contact_id,)).fetchone()
        if not contact:
            flash("Contato não encontrado.", "error")
            return redirect(url_for("index"))
        if request.method == "POST":
            name = request.form["name"].strip()
            if not name:
                flash("O nome é obrigatório.", "error")
                return render_template("form.html", contact=contact, action="Editar")
            conn.execute(
                "UPDATE contacts SET name=?, phone=?, email=?, address=?, birthday=? WHERE id=?",
                (
                    name,
                    request.form["phone"].strip(),
                    request.form["email"].strip(),
                    request.form["address"].strip(),
                    request.form["birthday"].strip(),
                    contact_id,
                ),
            )
            flash(f'Contato "{name}" atualizado com sucesso!', "success")
            return redirect(url_for("index"))
    return render_template("form.html", contact=contact, action="Editar")


@app.route("/delete/<int:contact_id>", methods=["POST"])
def delete(contact_id):
    with get_db() as conn:
        contact = conn.execute("SELECT name FROM contacts WHERE id = ?", (contact_id,)).fetchone()
        if contact:
            conn.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
            flash(f'Contato "{contact["name"]}" removido.', "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
