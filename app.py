
# from flask import Flask, render_template, request, redirect, url_for, session, flash
# from werkzeug.security import generate_password_hash, check_password_hash
# import sqlite3
# from datetime import datetime
# import numpy as np
# import joblib
# import pytesseract
# from PIL import Image
# import re
# import requests
# import secrets
# import json

# app = Flask(__name__)
# app.secret_key = "mediflux-hackathon-secret-key"

# # Load Models
# rf = joblib.load("rf.pkl")
# gb = joblib.load("gb.pkl")
# lr = joblib.load("lr.pkl")
# scaler = joblib.load("scaler.pkl")

# # ---------- DATABASE SETUP ----------
# def get_db_connection():
#     conn = sqlite3.connect('database.db')
#     conn.row_factory = sqlite3.Row
#     return conn

# def init_db():
#     conn = get_db_connection()
#     conn.execute('''CREATE TABLE IF NOT EXISTS users (
#                         id INTEGER PRIMARY KEY AUTOINCREMENT, 
#                         username TEXT UNIQUE NOT NULL, 
#                         password TEXT NOT NULL)''')
#     conn.execute('''CREATE TABLE IF NOT EXISTS history (
#                         id INTEGER PRIMARY KEY AUTOINCREMENT, 
#                         user_id INTEGER NOT NULL, 
#                         date TEXT NOT NULL, 
#                         alt REAL, ast REAL, bilirubin REAL, albumin REAL, platelets REAL, 
#                         risk REAL, level TEXT, color TEXT, 
#                         FOREIGN KEY (user_id) REFERENCES users (id))''')
    
#     try:
#         conn.execute("ALTER TABLE history ADD COLUMN reasons TEXT")
#         conn.execute("ALTER TABLE history ADD COLUMN abnormal_count INTEGER")
#         conn.execute("ALTER TABLE history ADD COLUMN conditions TEXT")
#         conn.execute("ALTER TABLE history ADD COLUMN explanation TEXT")
#     except sqlite3.OperationalError:
#         pass 

#     conn.commit()
#     conn.close()

# init_db()

# # ---------- FORMAT ----------
# def format_to_lines(text):
#     lines = [l.strip() for l in text.split("\n") if l.strip()]
#     return "\n".join([f"• {l}" if not l.startswith("•") else l for l in lines])

# # ---------- OLLAMA ----------
# def call_ollama(prompt):
#     try:
#         res = requests.post(
#             "http://127.0.0.1:11434/api/generate",
#             json={"model": "llama3", "prompt": prompt, "stream": False},
#             timeout=60
#         )
#         return res.json().get("response", "")
#     except:
#         return "AI unavailable. Please ensure Ollama is running locally."

# # ---------- EXPLANATION ----------
# def generate_explanation(values, risk, level):
#     prompt = f"""
# Explain clearly for a patient:
# ALT {values['ALT']}, AST {values['AST']}, Bilirubin {values['Bilirubin']},
# Albumin {values['Albumin']}, Platelets {values['Platelets']}
# Risk: {risk}% ({level})

# Give:
# Summary
# Key Issues
# Advice
# """
#     return format_to_lines(call_ollama(prompt))

# # ---------- ML ----------
# def predict_risk(values):
#     features = np.array([[values["ALT"], values["AST"], values["Bilirubin"], values["Albumin"], values["Platelets"]]])
#     features = scaler.transform(features)

#     probs = [
#         rf.predict_proba(features)[0][1],
#         gb.predict_proba(features)[0][1],
#         lr.predict_proba(features)[0][1]
#     ]

#     risk = round(sum(probs) / 3 * 100, 2)

#     if risk < 30:
#         level, color = "Low", "green"
#     elif risk < 70:
#         level, color = "Medium", "orange"
#     else:
#         level, color = "High", "red"

#     reasons = []
#     if values["ALT"] > 50: reasons.append("High ALT")
#     if values["AST"] > 50: reasons.append("High AST")
#     if values["Bilirubin"] > 1.2: reasons.append("High Bilirubin")
#     if values["Albumin"] < 3.5: reasons.append("Low Albumin")
#     if values["Platelets"] < 150: reasons.append("Low Platelets")

#     abnormal_count = len(reasons)

#     conditions = []
#     if values["ALT"] > 70 and values["AST"] > 70: conditions.append("Possible Hepatitis (Liver Inflammation)")
#     if values["Bilirubin"] > 2: conditions.append("Possible Jaundice or Liver Dysfunction")
#     if values["Albumin"] < 3.2: conditions.append("Possible Chronic Liver Disease")
#     if values["Platelets"] < 130: conditions.append("Possible Cirrhosis Risk")
#     if values["ALT"] > 50 and values["AST"] > 50 and values["Bilirubin"] > 1.5: conditions.append("Possible Fatty Liver Disease")

#     explanation = generate_explanation(values, risk, level)

#     return risk, level, color, reasons, abnormal_count, conditions, explanation

# # ---------- AUTHENTICATION ROUTES ----------
# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if request.method == 'POST':
#         action = request.form.get('action')
#         username = request.form['username'].strip()
#         password = request.form['password'].strip()
        
#         conn = get_db_connection()
        
#         if action == 'register':
#             try:
#                 hashed_pw = generate_password_hash(password)
#                 conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_pw))
#                 conn.commit()
#                 flash("Registration successful! Please log in.", "success")
#             except sqlite3.IntegrityError:
#                 flash("Username already exists.", "error")
        
#         elif action == 'login':
#             user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
#             if user and check_password_hash(user['password'], password):
#                 session['user_id'] = user['id']
#                 session['username'] = user['username']
#                 conn.close()
#                 return redirect(url_for('home'))
#             else:
#                 flash("Invalid username or password.", "error")
                
#         conn.close()
        
#     return render_template('login.html')

# @app.route('/logout')
# def logout():
#     session.clear()
#     return redirect(url_for('home'))

# @app.route('/history')
# def history():
#     if 'user_id' not in session:
#         return redirect(url_for('login'))
        
#     conn = get_db_connection()
#     records = conn.execute('SELECT * FROM history WHERE user_id = ? ORDER BY id DESC', (session['user_id'],)).fetchall()
#     conn.close()
    
#     return render_template('history.html', records=records)

# # ---------- AUTO-HEALING VIEW ROUTE ----------
# @app.route('/view/<int:record_id>')
# def view_record(record_id):
#     if 'user_id' not in session:
#         return redirect(url_for('login'))

#     conn = get_db_connection()
#     row = conn.execute('SELECT * FROM history WHERE id = ? AND user_id = ?', (record_id, session['user_id'])).fetchone()

#     if row:
#         values = {
#             "ALT": row['alt'], "AST": row['ast'], "Bilirubin": row['bilirubin'],
#             "Albumin": row['albumin'], "Platelets": row['platelets']
#         }
        
#         # If it's an old record without an AI explanation, regenerate it now!
#         if not row['explanation']:
#             risk, level, color, reasons, abnormal_count, conditions, explanation = predict_risk(values)
            
#             # Save it so it never has to generate again
#             conn.execute('''UPDATE history 
#                             SET reasons=?, abnormal_count=?, conditions=?, explanation=? 
#                             WHERE id=?''', 
#                          (json.dumps(reasons), abnormal_count, json.dumps(conditions), explanation, record_id))
#             conn.commit()
#         else:
#             try:
#                 reasons = json.loads(row['reasons']) if row['reasons'] else []
#                 conditions = json.loads(row['conditions']) if row['conditions'] else []
#                 explanation = row['explanation']
#                 abnormal_count = row['abnormal_count'] or 0
#                 risk = row['risk']
#                 level = row['level']
#                 color = row['color']
#             except:
#                 reasons, conditions, explanation, abnormal_count = [], [], "Data format error.", 0
#                 risk, level, color = row['risk'], row['level'], row['color']

#         conn.close()

#         session['values'] = values
#         session['result'] = (risk, level, color, reasons, abnormal_count, conditions, explanation)
#         session.pop('answer', None)

#         return redirect(url_for('result'))

#     conn.close()
#     return redirect(url_for('history'))

# # ---------- CORE ROUTES ----------
# @app.route('/')
# def home():
#     return render_template("index.html")

# def save_to_history(values, risk, level, color, reasons, abnormal_count, conditions, explanation):
#     if 'user_id' in session:
#         conn = get_db_connection()
#         conn.execute('''INSERT INTO history 
#                         (user_id, date, alt, ast, bilirubin, albumin, platelets, risk, level, color, reasons, abnormal_count, conditions, explanation) 
#                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
#                      (session['user_id'], datetime.now().strftime("%b %d, %Y %H:%M"),
#                       values['ALT'], values['AST'], values['Bilirubin'], values['Albumin'], values['Platelets'],
#                       risk, level, color, json.dumps(reasons), abnormal_count, json.dumps(conditions), explanation))
#         conn.commit()
#         conn.close()

# @app.route('/predict', methods=['POST'])
# def predict():
#     values = {k: float(request.form[k]) for k in ["ALT","AST","Bilirubin","Albumin","Platelets"]}
#     result = predict_risk(values)
    
#     session['values'] = values
#     session['result'] = result
#     session.pop('answer', None)
    
#     save_to_history(values, result[0], result[1], result[2], result[3], result[4], result[5], result[6])
#     return redirect(url_for('result'))

# @app.route('/upload', methods=['POST'])
# def upload():
#     file = request.files['file']
#     img = Image.open(file)
#     text = pytesseract.image_to_string(img)

#     def extract(pattern):
#         m = re.search(pattern, text, re.IGNORECASE)
#         return float(m.group(1)) if m else 0

#     values = {
#         "ALT": extract(r"ALT.*?(\d+\.?\d*)"),
#         "AST": extract(r"AST.*?(\d+\.?\d*)"),
#         "Bilirubin": extract(r"Bilirubin.*?(\d+\.?\d*)"),
#         "Albumin": extract(r"Albumin.*?(\d+\.?\d*)"),
#         "Platelets": extract(r"Platelets.*?(\d+)")
#     }

#     result = predict_risk(values)
#     session['values'] = values
#     session['result'] = result
#     session.pop('answer', None)

#     save_to_history(values, result[0], result[1], result[2], result[3], result[4], result[5], result[6])
#     return redirect(url_for('result'))

# @app.route('/ask', methods=['POST'])
# def ask():
#     question = request.form['question']
#     values = session['values']
#     risk, level, *_ = session['result']

#     prompt = f"Patient: {values}\nRisk: {risk}% ({level})\nQuestion: {question}\nGive short, helpful, reassuring advice in 3 lines."
#     answer = format_to_lines(call_ollama(prompt))
#     session['answer'] = answer
#     return redirect(url_for('result'))

# @app.route('/result')
# def result():
#     if 'result' not in session:
#         return redirect(url_for('home'))

#     risk, level, color, reasons, abnormal_count, conditions, explanation = session['result']
#     answer = session.get('answer')

#     return render_template("result.html",
#                            risk=risk, level=level, color=color,
#                            reasons=reasons, abnormal_count=abnormal_count,
#                            conditions=conditions, explanation=explanation,
#                            answer=answer)

# if __name__ == "__main__":
#     app.run(debug=True)





from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from datetime import datetime
import numpy as np
import joblib
import pytesseract
from PIL import Image
import re
import requests
import secrets
import json

app = Flask(__name__)
app.secret_key = "mediflux-hackathon-secret-key"

# Load Models
rf = joblib.load("rf.pkl")
gb = joblib.load("gb.pkl")
lr = joblib.load("lr.pkl")
scaler = joblib.load("scaler.pkl")

# ---------- DATABASE SETUP ----------
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT, 
                        username TEXT UNIQUE NOT NULL, 
                        password TEXT NOT NULL)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT, 
                        user_id INTEGER NOT NULL, 
                        date TEXT NOT NULL, 
                        alt REAL, ast REAL, bilirubin REAL, albumin REAL, platelets REAL, 
                        risk REAL, level TEXT, color TEXT, 
                        FOREIGN KEY (user_id) REFERENCES users (id))''')
    
    try:
        conn.execute("ALTER TABLE history ADD COLUMN reasons TEXT")
        conn.execute("ALTER TABLE history ADD COLUMN abnormal_count INTEGER")
        conn.execute("ALTER TABLE history ADD COLUMN conditions TEXT")
        conn.execute("ALTER TABLE history ADD COLUMN explanation TEXT")
    except sqlite3.OperationalError:
        pass 

    conn.commit()
    conn.close()

init_db()

# ---------- FORMAT ----------
def format_to_lines(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    return "\n".join([f"• {l}" if not l.startswith("•") else l for l in lines])

# ---------- OLLAMA ----------
def call_ollama(prompt):
    try:
        res = requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={"model": "llama3", "prompt": prompt, "stream": False},
            timeout=60
        )
        return res.json().get("response", "")
    except:
        return "AI unavailable. Please ensure Ollama is running locally."

# ---------- EXPLANATION ----------
def generate_explanation(values, risk, level):
    prompt = f"""
Explain clearly for a patient:
ALT {values['ALT']}, AST {values['AST']}, Bilirubin {values['Bilirubin']},
Albumin {values['Albumin']}, Platelets {values['Platelets']}
Risk: {risk}% ({level})

Give:
Summary
Key Issues
Advice
"""
    return format_to_lines(call_ollama(prompt))

# ---------- ML ----------
def predict_risk(values):
    features = np.array([[values["ALT"], values["AST"], values["Bilirubin"], values["Albumin"], values["Platelets"]]])
    features = scaler.transform(features)

    probs = [
        rf.predict_proba(features)[0][1],
        gb.predict_proba(features)[0][1],
        lr.predict_proba(features)[0][1]
    ]

    risk = round(sum(probs) / 3 * 100, 2)

    if risk < 30:
        level, color = "Low", "green"
    elif risk < 70:
        level, color = "Medium", "orange"
    else:
        level, color = "High", "red"

    reasons = []
    if values["ALT"] > 50: reasons.append("High ALT")
    if values["AST"] > 50: reasons.append("High AST")
    if values["Bilirubin"] > 1.2: reasons.append("High Bilirubin")
    if values["Albumin"] < 3.5: reasons.append("Low Albumin")
    if values["Platelets"] < 150: reasons.append("Low Platelets")

    abnormal_count = len(reasons)

    conditions = []
    if values["ALT"] > 70 and values["AST"] > 70: conditions.append("Possible Hepatitis (Liver Inflammation)")
    if values["Bilirubin"] > 2: conditions.append("Possible Jaundice or Liver Dysfunction")
    if values["Albumin"] < 3.2: conditions.append("Possible Chronic Liver Disease")
    if values["Platelets"] < 130: conditions.append("Possible Cirrhosis Risk")
    if values["ALT"] > 50 and values["AST"] > 50 and values["Bilirubin"] > 1.5: conditions.append("Possible Fatty Liver Disease")

    explanation = generate_explanation(values, risk, level)

    return risk, level, color, reasons, abnormal_count, conditions, explanation

# ---------- AUTHENTICATION ROUTES ----------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        action = request.form.get('action')
        username = request.form['username'].strip()
        password = request.form['password'].strip()
        
        conn = get_db_connection()
        
        if action == 'register':
            try:
                hashed_pw = generate_password_hash(password)
                conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_pw))
                conn.commit()
                flash("Registration successful! Please log in.", "success")
            except sqlite3.IntegrityError:
                flash("Username already exists.", "error")
        
        elif action == 'login':
            user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['id']
                session['username'] = user['username']
                conn.close()
                return redirect(url_for('home'))
            else:
                flash("Invalid username or password.", "error")
                
        conn.close()
        
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/history')
def history():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    records = conn.execute('SELECT * FROM history WHERE user_id = ? ORDER BY id DESC', (session['user_id'],)).fetchall()
    conn.close()
    
    return render_template('history.html', records=records)

# ---------- AUTO-HEALING VIEW ROUTE ----------
@app.route('/view/<int:record_id>')
def view_record(record_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    row = conn.execute('SELECT * FROM history WHERE id = ? AND user_id = ?', (record_id, session['user_id'])).fetchone()

    if row:
        values = {
            "ALT": row['alt'], "AST": row['ast'], "Bilirubin": row['bilirubin'],
            "Albumin": row['albumin'], "Platelets": row['platelets']
        }
        
        # If it's an old record without an AI explanation, regenerate it now!
        if not row['explanation']:
            risk, level, color, reasons, abnormal_count, conditions, explanation = predict_risk(values)
            
            # Save it so it never has to generate again
            conn.execute('''UPDATE history 
                            SET reasons=?, abnormal_count=?, conditions=?, explanation=? 
                            WHERE id=?''', 
                         (json.dumps(reasons), abnormal_count, json.dumps(conditions), explanation, record_id))
            conn.commit()
        else:
            try:
                reasons = json.loads(row['reasons']) if row['reasons'] else []
                conditions = json.loads(row['conditions']) if row['conditions'] else []
                explanation = row['explanation']
                abnormal_count = row['abnormal_count'] or 0
                risk = row['risk']
                level = row['level']
                color = row['color']
            except:
                reasons, conditions, explanation, abnormal_count = [], [], "Data format error.", 0
                risk, level, color = row['risk'], row['level'], row['color']

        conn.close()

        session['values'] = values
        session['result'] = (risk, level, color, reasons, abnormal_count, conditions, explanation)
        session.pop('answer', None)

        return redirect(url_for('result'))

    conn.close()
    return redirect(url_for('history'))

# ---------- CORE ROUTES ----------
@app.route('/')
def home():
    return render_template("index.html")

def save_to_history(values, risk, level, color, reasons, abnormal_count, conditions, explanation):
    if 'user_id' in session:
        conn = get_db_connection()
        conn.execute('''INSERT INTO history 
                        (user_id, date, alt, ast, bilirubin, albumin, platelets, risk, level, color, reasons, abnormal_count, conditions, explanation) 
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (session['user_id'], datetime.now().strftime("%b %d, %Y %H:%M"),
                      values['ALT'], values['AST'], values['Bilirubin'], values['Albumin'], values['Platelets'],
                      risk, level, color, json.dumps(reasons), abnormal_count, json.dumps(conditions), explanation))
        conn.commit()
        conn.close()

@app.route('/predict', methods=['POST'])
def predict():
    values = {k: float(request.form[k]) for k in ["ALT","AST","Bilirubin","Albumin","Platelets"]}
    result = predict_risk(values)
    
    session['values'] = values
    session['result'] = result
    session.pop('answer', None)
    
    save_to_history(values, result[0], result[1], result[2], result[3], result[4], result[5], result[6])
    return redirect(url_for('result'))

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    img = Image.open(file)
    text = pytesseract.image_to_string(img)

    def extract(pattern):
        m = re.search(pattern, text, re.IGNORECASE)
        return float(m.group(1)) if m else 0

    values = {
        "ALT": extract(r"ALT.*?(\d+\.?\d*)"),
        "AST": extract(r"AST.*?(\d+\.?\d*)"),
        "Bilirubin": extract(r"Bilirubin.*?(\d+\.?\d*)"),
        "Albumin": extract(r"Albumin.*?(\d+\.?\d*)"),
        "Platelets": extract(r"Platelets.*?(\d+)")
    }

    result = predict_risk(values)
    session['values'] = values
    session['result'] = result
    session.pop('answer', None)

    save_to_history(values, result[0], result[1], result[2], result[3], result[4], result[5], result[6])
    return redirect(url_for('result'))

@app.route('/ask', methods=['POST'])
def ask():
    question = request.form['question']
    values = session['values']
    risk, level, *_ = session['result']

    prompt = f"Patient: {values}\nRisk: {risk}% ({level})\nQuestion: {question}\nGive short, helpful, reassuring advice in 3 lines."
    answer = format_to_lines(call_ollama(prompt))
    session['answer'] = answer
    return redirect(url_for('result'))

@app.route('/result')
def result():
    if 'result' not in session:
        return redirect(url_for('home'))

    risk, level, color, reasons, abnormal_count, conditions, explanation = session['result']
    answer = session.get('answer')

    return render_template("result.html",
                           risk=risk, level=level, color=color,
                           reasons=reasons, abnormal_count=abnormal_count,
                           conditions=conditions, explanation=explanation,
                           answer=answer)

# if __name__ == "__main__":
#     # RUNS ON 0.0.0.0 SO OTHER DEVICES ON YOUR WIFI CAN CONNECT!
#     app.run(host='0.0.0.0', port=5000, debug=False)

if __name__ == "__main__":
    import socket
    
    def get_local_ip():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(('8.8.8.8', 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"

    local_ip = get_local_ip()
    # CHANGED TO 8080 TO AVOID MAC SYSTEM CONFLICTS
    port = 8080 
    local_url = f"http://{local_ip}:{port}"
    
    print("\n" + "="*60)
    print("🚀 MEDIFLUX AI IS LIVE!")
    print(f"👉 Access on this Mac: http://127.0.0.1:{port}")
    print(f"👉 Access on Phone:   {local_url}")
    print("="*60 + "\n")

    try:
        import qrcode
        img = qrcode.make(local_url)
        img.save("scan_me.png")
    except:
        pass

    app.run(host='0.0.0.0', port=port, debug=False)