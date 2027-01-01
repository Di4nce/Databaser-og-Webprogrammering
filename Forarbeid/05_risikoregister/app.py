from dotenv import load_dotenv
load_dotenv()
import os
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, jsonify, abort, session
from mysql.connector import errors
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
import time

app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
app.config["SESSION_COOKIE_HTTPONLY"] = True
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

MAKS_FORSOK = 5
SPERRETID = 15 * 60
mislykkede = {}


def er_sperret(nokkel):
    naa = time.time()
    forsok = [t for t in mislykkede.get(nokkel, []) if naa - t < SPERRETID]
    mislykkede[nokkel] = forsok
    return len(forsok) >= MAKS_FORSOK

@app.context_processor
def legg_til_csrf():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return {"csrf_token": session["csrf_token"]}


@app.before_request
def csrf_sjekk():
    if request.method == "POST":
        token = session.get("csrf_token", "")
        sendt = request.form.get("csrf_token", "")
        if not token or not secrets.compare_digest(token, sendt):
            abort(400)

@app.route("/")
@login_kreves
def forside():
    db = hent_forbindelse()
    cursor = db.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, tittel, sannsynlighet, konsekvens, score, status "
        "FROM risikoer WHERE bruker_id = %s ORDER BY score DESC",
        (session["bruker_id"],),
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
            "INSERT INTO risikoer (tittel, beskrivelse, sannsynlighet, konsekvens, bruker_id) "
            "VALUES (%s, %s, %s, %s, %s)",
            (
                request.form["tittel"],
                request.form["beskrivelse"],
                request.form["sannsynlighet"],
                request.form["konsekvens"],
                session["bruker_id"],
            ),
        )
        db.commit()
        cursor.close()
        db.close()
        return redirect(url_for("forside"))
    return render_template("ny.html")

def egen_risiko(cursor, risiko_id):
    cursor.execute(
        "SELECT id, tittel, beskrivelse, sannsynlighet, konsekvens, score, status "
        "FROM risikoer WHERE id = %s AND bruker_id = %s",
        (risiko_id, session["bruker_id"]),
    )
    return cursor.fetchone()

@app.route("/slett/<int:risiko_id>", methods=["POST"])
@login_kreves
def slett_risiko(risiko_id):
    db = hent_forbindelse()
    cursor = db.cursor()
    cursor.execute(
        "DELETE FROM risikoer WHERE id = %s AND bruker_id = %s",
        (risiko_id, session["bruker_id"]),
    )
    db.commit()
    cursor.close()
    db.close()
    return redirect(url_for("forside"))

@app.route("/rediger/<int:risiko_id>", methods=["GET", "POST"])
@login_kreves
def rediger_risiko(risiko_id):
    db = hent_forbindelse()
    cursor = db.cursor(dictionary=True)

    risiko = egen_risiko(cursor, risiko_id)
    if risiko is None:
        cursor.close()
        db.close()
        abort(404)

    if request.method == "POST":
        cursor.execute(
            "UPDATE risikoer "
            "SET tittel = %s, beskrivelse = %s, sannsynlighet = %s, konsekvens = %s "
            "WHERE id = %s AND bruker_id = %s",
            (
                request.form["tittel"],
                request.form["beskrivelse"],
                request.form["sannsynlighet"],
                request.form["konsekvens"],
                risiko_id,
                session["bruker_id"],
            ),
        )
        db.commit()
        cursor.close()
        db.close()
        return redirect(url_for("forside"))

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
            "WHERE bruker_id = %s AND status = %s ORDER BY score DESC",
            (session["bruker_id"], status),
        )
    else:
        cursor.execute(
            "SELECT id, tittel, score, status FROM risikoer "
            "WHERE bruker_id = %s ORDER BY score DESC",
            (session["bruker_id"],),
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

    risiko = egen_risiko(cursor, risiko_id)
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
    cursor = db.cursor(dictionary=True)

    if egen_risiko(cursor, risiko_id) is None:
        cursor.close()
        db.close()
        abort(404)

    cursor.execute(
        "INSERT INTO tiltak (tittel, ansvarlig, frist, risiko_id) "
        "VALUES (%s, %s, %s, %s)",
        (request.form["tittel"], request.form["ansvarlig"], frist, risiko_id),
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

    cursor.execute(
        "SELECT tiltak.risiko_id FROM tiltak "
        "JOIN risikoer ON tiltak.risiko_id = risikoer.id "
        "WHERE tiltak.id = %s AND risikoer.bruker_id = %s",
        (tiltak_id, session["bruker_id"]),
    )
    rad = cursor.fetchone()
    if rad is None:
        cursor.close()
        db.close()
        abort(404)

    cursor.execute("DELETE FROM tiltak WHERE id = %s", (tiltak_id,))
    db.commit()
    cursor.close()
    db.close()
    return redirect(url_for("risiko_detalj", risiko_id=rad["risiko_id"]))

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
        nokkel = (request.remote_addr, brukernavn.lower())

        if er_sperret(nokkel):
            feil = "For mange mislykkede forsøk. Prøv igjen senere."
            return render_template("login.html", feil=feil), 429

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
            mislykkede.pop(nokkel, None)
            session.clear()
            session["bruker_id"] = bruker["id"]
            session["brukernavn"] = bruker["brukernavn"]
            return redirect(url_for("forside"))

        mislykkede.setdefault(nokkel, []).append(time.time())
        feil = "Feil brukernavn eller passord."

    return render_template("login.html", feil=feil)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")