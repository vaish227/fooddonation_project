# AUTH MODULE
from flask import Flask, render_template, request, redirect, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, create_tables

app = Flask(__name__)
app.secret_key = "food_donation_secret"

create_tables()

# ================= HOME =================
@app.route('/')
def home():
    return render_template('index.html')


# ================= LOGIN =================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        tables = {
            "donor": "donors",
            "ngo": "ngos",
            "volunteer": "volunteers",
            "admin": "admins"
        }

        for role, table in tables.items():
            cursor.execute(
                f"SELECT * FROM {table} WHERE email=%s",
                (email,)
            )
            user = cursor.fetchone()

            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['id']
                session['role'] = role
                session['name'] = user['name'] if 'name' in user else "Admin"

                cursor.close()
                conn.close()

                if role == "donor":
                    return redirect('/donor_dashboard')
                elif role == "ngo":
                    return redirect('/ngo_dashboard')
                elif role == "volunteer":
                    return redirect('/volunteer_dashboard')
                else:
                    return redirect('/admin_dashboard')

        cursor.close()
        conn.close()
        return "Invalid Credentials"

    return render_template('login.html')


# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# ================= DASHBOARDS =================

@app.route('/donor_dashboard')
def donor_dashboard():
    if session.get('role') != 'donor':
        return redirect('/login')
    return render_template('donor_dashboard.html')


@app.route('/ngo_dashboard')
def ngo_dashboard():
    if session.get('role') != 'ngo':
        return redirect('/login')
    return render_template('ngo_dashboard.html')


@app.route('/volunteer_dashboard')
def volunteer_dashboard():
    if session.get('role') != 'volunteer':
        return redirect('/login')
    return render_template('volunteer_dashboard.html')


@app.route('/admin_dashboard')
def admin_dashboard():
    if session.get('role') != 'admin':
        return redirect('/login')
    return render_template('admin_dashboard.html')


# ================= VOLUNTEER API =================

@app.route('/api/volunteer/assignments')
def get_assignments():
    if session.get('role') != 'volunteer':
        return jsonify({"error": "Unauthorized"}), 403

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT id, donor_name, food_type, quantity,
               pickup_time, address, details,
               distance_km, status
        FROM donations
    """)

    donations = cursor.fetchall()

    result = []
    for d in donations:
        result.append({
            "id": d["id"],
            "donor": d["donor_name"],
            "food_type": d["food_type"],
            "quantity": d["quantity"],
            "pickup_time": d["pickup_time"],
            "address": d["address"],
            "details": d["details"],
            "distance_km": d["distance_km"],
            "status": d["status"]
        })

    cursor.close()
    conn.close()
    return jsonify(result)


@app.route('/api/volunteer/claim', methods=['POST'])
def claim_donation():
    if session.get('role') != 'volunteer':
        return jsonify({"error": "Unauthorized"}), 403

    data = request.json
    donation_id = data.get("donation_id")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE donations
        SET status='claimed'
        WHERE id=%s
    """, (donation_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"message": "Donation claimed"})


@app.route('/api/volunteer/complete', methods=['POST'])
def complete_donation():
    if session.get('role') != 'volunteer':
        return jsonify({"error": "Unauthorized"}), 403

    data = request.json
    donation_id = data.get("donation_id")

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE donations
        SET status='completed'
        WHERE id=%s
    """, (donation_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"message": "Donation completed"})


# ================= RUN =================

if __name__ == '__main__':
    app.run(debug=True)


# ================= ADMIN MODULE =================

@app.route('/admin')
def admin_dashboard():
    conn = get_db_connection()
    
    users = conn.execute("SELECT * FROM users").fetchall()
    donations = conn.execute("SELECT * FROM donations").fetchall()
    
    total_users = len(users)
    total_donations = len(donations)

    conn.close()

    return render_template(
        'admin_dashboard.html',
        users=users,
        donations=donations,
        total_users=total_users,
        total_donations=total_donations
    )


@app.route('/admin/analytics')
def admin_analytics():
    conn = get_db_connection()

    total_food = conn.execute("SELECT COUNT(*) FROM donations").fetchone()[0]
    total_ngos = conn.execute("SELECT COUNT(*) FROM ngos").fetchone()[0]

    conn.close()

    return {
        "total_food": total_food,
        "total_ngos": total_ngos
    }



@app.route('/admin/map-data')
def map_data():
    conn = get_db_connection()

    donations = conn.execute(
        "SELECT address, food_type FROM donations"
    ).fetchall()

    conn.close()

    data = []

    for d in donations:
        try:
            lat, lng = d["address"].split(",")

            data.append({
                "lat": float(lat),
                "lng": float(lng),
                "food": d["food_type"]
            })
        except:
            continue  # skip invalid data

    return {"locations": data}
