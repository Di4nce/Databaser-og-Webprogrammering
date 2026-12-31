from dotenv import load_dotenv
load_dotenv()
import os
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, jsonify, abort

app = Flask(__name__)

def hent_forbindelse():
    return mysql.connector.connect(
        host="localhost",
        user="Di4nce",
        password=os.environ["DB_PASSWORD"],
        database="risikoregister",
    )

@app.route("/")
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
def slett_risiko(risiko_id):
    db = hent_forbindelse()
    cursor = db.cursor()
    cursor.execute("DELETE FROM risikoer WHERE id = %s", (risiko_id,))
    db.commit()
    cursor.close()
    db.close()
    return redirect(url_for("forside"))

@app.route("/rediger/<int:risiko_id>", methods=["GET", "POST"])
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

if __name__ == "__main__":
    app.run(debug=True)