import os
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for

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

if __name__ == "__main__":
    app.run(debug=True)