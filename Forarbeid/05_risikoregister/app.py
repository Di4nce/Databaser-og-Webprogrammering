from dotenv import load_dotenv
load_dotenv()
import os
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, jsonify, abort, session
from mysql.connector import errors
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

def hent_forbindelse():
    return mysql.connector.connect(
        host="localhost",
        user="Di4nce",
        password=os.environ["DB_PASSWORD"],
        database="risikoregister",
    )

from functools import wraps

def login_kreves(f):
    @wraps(f)
    def innpakket(*args, **kwargs):
        if "bruker_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return innpakket

@app.route("/")
@login_kreves
def forside():
    db = hent_forbindelse()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, tittel, sannsynlighet, konsekvens, score, status "
        "FROM risikoer ORDER BY score DESC"
    )
    risikoer = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template("risikoer.html", risikoer=risikoer)

@app.route("/ny", methods=["GET", "POST"])
@login_kreves
def ny_risiko():
    if request.method == "POST":
        db = hent_forbindelse()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO risikoer (tittel, beskrivelse, sannsynlighet, konsekvens) "
            "VALUES (%s, %s, %s, %s)",
            (
                request.form["tittel"],
                request.form["beskrivelse"],
                request.form["sannsynlighet"],
                request.form["konsekvens"],
            ),
        )
        db.commit()
        cursor.close()
        db.close()
        return redirect(url_for("forside"))
    return render_template("ny.html")

@app.route("/slett/<int:risiko_id>", methods=["POST"])
@login_kreves
def slett_risiko(risiko_id):
    db = hent_forbindelse()
    cursor = db.cursor()
    cursor.execute("DELETE FROM risikoer WHERE id = %s", (risiko_id,))
    db.commit()
    cursor.close()
    db.close()
    return redirect(url_for("forside"))

@app.route("/rediger/<int:risiko_id>", methods=["GET", "POST"])
@login_kreves
def rediger_risiko(risiko_id):
    db = hent_forbindelse()
    cursor = db.cursor(dictionary=True)

    if request.method == "POST":
        cursor.execute(
            "UPDATE risikoer "
            "SET tittel = %s, beskrivelse = %s, sannsynlighet = %s, konsekvens = %s "
            "WHERE id = %s",
            (
                request.form["tittel"],
                request.form["beskrivelse"],
                request.form["sannsynlighet"],
                request.form["konsekvens"],
                risiko_id,
            ),
        )
        db.commit()
        cursor.close()
        db.close()
        return redirect(url_for("forside"))

    cursor.execute(
        "SELECT id, tittel, beskrivelse, sannsynlighet, konsekvens "
        "FROM risikoer WHERE id = %s",
        (risiko_id,),
    )
    risiko = cursor.fetchone()
    cursor.close()
    db.close()
    return render_template("rediger.html", risiko=risiko)

@app.route("/api/risikoer")
def api_risikoer():
    if "bruker_id" not in session:
        return jsonify({"feil": "Ikke innlogget"}), 401
    status = request.args.get("status")
    db = hent_forbindelse()
    cursor = db.cursor(dictionary=True)
    if status:
        cursor.execute(
            "SELECT id, tittel, score, status FROM risikoer "
            "WHERE status = %s ORDER BY score DESC",
            (status,),
        )
    else:
        cursor.execute(
            "SELECT id, tittel, score, status FROM risikoer ORDER BY score DESC"
        )
    risikoer = cursor.fetchall()
    cursor.close()
    db.close()
    return jsonify(risikoer)

@app.route("/risiko/<int:risiko_id>")
@login_kreves
def risiko_detalj(risiko_id):
    db = hent_forbindelse()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT id, tittel, beskrivelse, sannsynlighet, konsekvens, score, status "
        "FROM risikoer WHERE id = %s",
        (risiko_id,),
    )
    risiko = cursor.fetchone()
    if risiko is None:
        cursor.close()
        db.close()
        abort(404)

    cursor.execute(
        "SELECT id, tittel, ansvarlig, frist "
        "FROM tiltak WHERE risiko_id = %s ORDER BY frist",
        (risiko_id,),
    )
    tiltak = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template("risiko.html", risiko=risiko, tiltak=tiltak)

@app.route("/risiko/<int:risiko_id>/tiltak", methods=["POST"])
@login_kreves
def nytt_tiltak(risiko_id):
    frist = request.form["frist"] or None
    db = hent_forbindelse()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO tiltak (tittel, ansvarlig, frist, risiko_id) "
        "VALUES (%s, %s, %s, %s)",
        (
            request.form["tittel"],
            request.form["ansvarlig"],
            frist,
            risiko_id,
        ),
    )
    db.commit()
    cursor.close()
    db.close()
    return redirect(url_for("risiko_detalj", risiko_id=risiko_id))

@app.route("/tiltak/<int:tiltak_id>/slett", methods=["POST"])
@login_kreves
def slett_tiltak(tiltak_id):
    db = hent_forbindelse()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT risiko_id FROM tiltak WHERE id = %s", (tiltak_id,))
    tiltak = cursor.fetchone()
    if tiltak is None:
        cursor.close()
        db.close()
        abort(404)

    risiko_id = tiltak["risiko_id"]
    cursor.execute("DELETE FROM tiltak WHERE id = %s", (tiltak_id,))
    db.commit()
    cursor.close()
    db.close()
    return redirect(url_for("risiko_detalj", risiko_id=risiko_id))

@app.route("/registrer", methods=["GET", "POST"])
def registrer():
    feil = None
    if request.method == "POST":
        brukernavn = request.form["brukernavn"].strip()
        passord = request.form["passord"]

        if len(brukernavn) < 3 or len(passord) < 8:
            feil = "Brukernavn må ha minst 3 tegn og passord minst 8."
        else:
            hash_ = generate_password_hash(passord)
            db = hent_forbindelse()
            cursor = db.cursor()
            try:
                cursor.execute(
                    "INSERT INTO brukere (brukernavn, passord_hash) VALUES (%s, %s)",
                    (brukernavn, hash_),
                )
                db.commit()
            except errors.IntegrityError:
                feil = "Brukernavnet er allerede i bruk."
            finally:
                cursor.close()
                db.close()

            if feil is None:
                return redirect(url_for("login"))

    return render_template("registrer.html", feil=feil)

@app.route("/login", methods=["GET", "POST"])
def login():
    feil = None
    if request.method == "POST":
        brukernavn = request.form["brukernavn"].strip()
        passord = request.form["passord"]

        db = hent_forbindelse()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, brukernavn, passord_hash FROM brukere WHERE brukernavn = %s",
            (brukernavn,),
        )
        bruker = cursor.fetchone()
        cursor.close()
        db.close()

        if bruker and check_password_hash(bruker["passord_hash"], passord):
            session.clear()
            session["bruker_id"] = bruker["id"]
            session["brukernavn"] = bruker["brukernavn"]
            return redirect(url_for("forside"))
        feil = "Feil brukernavn eller passord."

    return render_template("login.html", feil=feil)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)