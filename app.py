from flask import Flask, render_template, request, redirect, url_for
import qrcode, os, sqlite3
from datetime import datetime

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/qrcodes'

# ---------- DATABASE SETUP ----------
def init_db():
    conn = sqlite3.connect('database.db')
    conn.execute('''CREATE TABLE IF NOT EXISTS cloakroom
                    (id INTEGER PRIMARY KEY AUTOINCREMENT,
                     name TEXT, item_desc TEXT, token TEXT UNIQUE,
                     time_in TEXT, time_out TEXT)''')
    conn.close()

init_db()

# ---------- HOME ----------
@app.route('/')
def home():
    return render_template('index.html')

# ---------- STORE ITEM ----------
@app.route('/store', methods=['GET', 'POST'])
def store():
    if request.method == 'POST':
        name = request.form['name']
        item_desc = request.form['item_desc']
        time_in = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Generate unique token and QR
        token = f"TKN{int(datetime.now().timestamp())}"
        qr_filename = f"{token}.png"
        qr_path = os.path.join(app.config['UPLOAD_FOLDER'], qr_filename)
        retrieval_url = request.host_url + "retrieve/" + token
        qr = qrcode.make(retrieval_url)
        qr.save(qr_path)

        # Save to database
        conn = sqlite3.connect('database.db')
        conn.execute("INSERT INTO cloakroom (name, item_desc, token, time_in) VALUES (?, ?, ?, ?)",
                     (name, item_desc, token, time_in))
        conn.commit()
        conn.close()

        # Render styled success page
        return render_template('success.html',
                               token=token,
                               qr_path=f"static/qrcodes/{qr_filename}",
                               name=name,
                               item_desc=item_desc)
    return render_template('store.html')

# ---------- RETRIEVE ITEM ----------
@app.route('/retrieve/<token>')
def retrieve_by_token(token):
    conn = sqlite3.connect('database.db')
    cursor = conn.execute("SELECT name, item_desc, token, time_in, time_out FROM cloakroom WHERE token=?", (token,))
    record = cursor.fetchone()

    if record:
        name, item_desc, token, time_in, time_out = record
        if not time_out:
            time_out = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute("UPDATE cloakroom SET time_out=? WHERE token=?", (time_out, token))
            conn.commit()

        details = {
            "name": name,
            "item_desc": item_desc,
            "token": token,
            "time_in": time_in,
            "time_out": time_out
        }
        message = "✅ Item retrieved successfully!"
    else:
        details = None
        message = "❌ Invalid Token! Please check and try again."

    conn.close()
    return render_template('retrieve.html', details=details, message=message)


# ---------- ADMIN DASHBOARD ----------
@app.route('/admin', methods=['GET', 'POST'])
def admin_dashboard():
    search_query = request.form.get('search', '').strip() if request.method == 'POST' else ''
    filter_status = request.form.get('status', 'all') if request.method == 'POST' else 'all'

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    query = "SELECT id, name, item_desc, token, time_in, time_out FROM cloakroom WHERE 1=1"
    params = []

    if search_query:
        query += " AND (name LIKE ? OR item_desc LIKE ? OR token LIKE ?)"
        params += [f"%{search_query}%", f"%{search_query}%", f"%{search_query}%"]

    if filter_status == 'stored':
        query += " AND time_out IS NULL"
    elif filter_status == 'retrieved':
        query += " AND time_out IS NOT NULL"

    cursor.execute(query + " ORDER BY id DESC", params)
    records = cursor.fetchall()
    conn.close()

    return render_template('admin.html',
                           records=records,
                           search_query=search_query,
                           filter_status=filter_status)

# ---------- DELETE RECORD ----------
@app.route('/delete', methods=['POST'])
def delete_entry():
    entry_id = request.form['id']
    conn = sqlite3.connect('database.db')
    conn.execute("DELETE FROM cloakroom WHERE id=?", (entry_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))


# ---------- MAIN ----------
if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    app.run(host='0.0.0.0', port=5000, debug=True)




