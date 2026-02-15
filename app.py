from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__)

DB_FILE = "hospital.db"

# Initialize database
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hospitals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            beds INTEGER,
            doctors INTEGER,
            status TEXT
        )
    """)
    # Clear old data
    cursor.execute("DELETE FROM hospitals")
    # Add default hospitals
    cursor.execute("INSERT INTO hospitals (name,beds,doctors,status) VALUES (?,?,?,?)",
                   ("City Hospital",5,3,"Available"))
    cursor.execute("INSERT INTO hospitals (name,beds,doctors,status) VALUES (?,?,?,?)",
                   ("Green Valley Hospital",2,1,"Available"))
    cursor.execute("INSERT INTO hospitals (name,beds,doctors,status) VALUES (?,?,?,?)",
                   ("Sunrise Medical Center",7,4,"Available"))
    conn.commit()
    conn.close()

# Home page
@app.route("/")
def home():
    return render_template("index.html")

# Send ambulance for selected stage
@app.route("/send_ambulance_stage", methods=["POST"])
def _stage():
    data = request.get_json()
    stage = data.get("stage", "Minor")
    msg = f"🚑 Ambulance is ON THE WAY! Patient stage: {stage.upper()}"
    return jsonify({"message": msg})

# Get hospital list
@app.route("/check_hospital")
def check_hospital():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT id,name,beds,doctors,status FROM hospitals")
    rows = cursor.fetchall()
    conn.close()
    hospitals = [{"id":r[0],"name":r[1],"beds":r[2],"doctors":r[3],"status":r[4]} for r in rows]
    return jsonify(hospitals)

# Send ambulance to hospital
@app.route("/send_ambulance/<int:id>", methods=["POST"])
def send_ambulance(id):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT beds FROM hospitals WHERE id=?",(id,))
    bed = cursor.fetchone()
    if bed and bed[0]>0:
        new_beds = bed[0]-1
        cursor.execute("UPDATE hospitals SET beds=?, status='🚑 ON THE WAY' WHERE id=?",(new_beds,id))
        conn.commit()
        conn.close()
        return jsonify({"message":"🚑 Ambulance is ON THE WAY to hospital!"})
    else:
        conn.close()
        return jsonify({"message":"❌ No beds available!"})

# Reset hospital database
@app.route("/reset_database")
def reset_database():
    init_db()
    return jsonify({"message":"✅ Hospital database reset!"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)