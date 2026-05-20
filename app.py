"""
app.py - CGD Help Desk Chatbot - Flask Backend
Air University Islamabad - Department of Computer Games Development
"""
import json, pickle, os, random, re, sqlite3, hashlib, secrets
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
DB_PATH   = os.path.join(BASE_DIR, 'database', 'cgd_helpdesk.db')
MODEL_DIR = os.path.join(BASE_DIR, 'models')

STOPWORDS = {
    'i','me','my','we','our','you','your','he','him','his','she','her','it','its',
    'they','them','what','which','who','this','that','these','those','am','is','are',
    'was','were','be','been','being','have','has','had','do','does','did','a','an',
    'the','and','but','if','or','as','of','at','by','for','with','about','to','from',
    'in','out','on','off','not','only','so','than','too','very','can','will','just',
    'should','now','please','tell','give','kya','kab','kahan','konsa','konsi','mujhe',
    'batao','hai','hain','ka','ki','ke','ko','se','mein','par','aur','ya','bhi',
    'woh','ap','tum','hum','jo','jab','kyun','kaise','kuch','sab'
}
SYNONYMS = {
    'mids':'midterm','mid':'midterm','ustaz':'teacher','professor':'teacher',
    'hod':'head of department','chairman':'head of department',
    'labs':'laboratory','lab':'laboratory','fee':'fees','tuition':'fees',
    'cgpa':'gpa','grade':'gpa','marks':'gpa','fyp':'final year project',
    'thesis':'final year project','unity':'game engine','unreal':'game engine',
    'godot':'game engine','scholarship':'financial aid','wazifa':'scholarship',
    'timetable':'schedule','timing':'schedule','admission':'admissions',
    'apply':'admissions','finals':'final exam','final':'final exam',
}

def preprocess_text(text):
    text = text.lower().strip()
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    tokens = text.split()
    tokens = [SYNONYMS.get(t, t) for t in tokens]
    tokens = ' '.join(tokens).split()
    tokens = [t for t in tokens if t not in STOPWORDS and len(t) > 1]
    return ' '.join(tokens)

model = None
intents_data = None

def load_model():
    global model, intents_data
    mp = os.path.join(MODEL_DIR, 'cgd_chatbot_model.pkl')
    ip = os.path.join(MODEL_DIR, 'intents_data.pkl')
    if os.path.exists(mp) and os.path.exists(ip):
        with open(mp,'rb') as f: model = pickle.load(f)
        with open(ip,'rb') as f: intents_data = pickle.load(f)
        print("AI Model loaded")
        return True
    return False

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL, password TEXT NOT NULL,
            role TEXT DEFAULT 'student', name TEXT, email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS chat_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT, user_message TEXT, bot_response TEXT,
            intent TEXT, confidence REAL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, content TEXT NOT NULL,
            category TEXT DEFAULT 'general', is_active INTEGER DEFAULT 1,
            created_by TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS faculty (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, designation TEXT, email TEXT,
            phone TEXT, room TEXT, office_hours TEXT, specialization TEXT, is_hod INTEGER DEFAULT 0);
    """)
    admin_pw = hashlib.sha256('admin123'.encode()).hexdigest()
    c.execute("INSERT OR IGNORE INTO users (username,password,role,name,email) VALUES (?,?,?,?,?)",
              ('admin',admin_pw,'admin','Administrator','admin@cgd.au.edu.pk'))
    anns = [
        ('Mid-Term Exams Schedule Released','Mid-term examinations will be held from November 11-22, 2024. Students must ensure minimum 75% attendance.','exam','admin'),
        ('Game Jam 2024 Registration Open','AU Game Jam 2024 registration is now open! Register at gamejam.cgd.au.edu.pk. Prize pool PKR 200,000!','event','admin'),
        ('New VR Lab Inaugurated','CGD proud to announce inauguration of Lab 103 - VR/AR Immersive Lab with Meta Quest 3 headsets!','facility','admin'),
        ('Scholarship Applications Open','Merit and need-based scholarship applications for Fall 2024 are now open. Deadline: September 30, 2024.','scholarship','admin'),
        ('Guest Lecture - Nerd Salad Games','Industry guest lecture by senior developer from Nerd Salad Games on November 25, 11AM, Auditorium A.','event','admin'),
    ]
    for a in anns:
        c.execute("INSERT OR IGNORE INTO announcements (title,content,category,created_by) VALUES (?,?,?,?)", a)
    fac = [
        ('Dr. Muhammad Atif Sarwar','HOD / Associate Professor','atif.sarwar@mail.au.edu.pk','+92-51-9262557 Ext.372','301','Mon-Fri 10AM-12PM','Game AI, Machine Learning',1),
        ('Dr. Sana Fatima','Assistant Professor','sana.fatima@mail.au.edu.pk','Ext.305','305','Mon,Wed,Fri 2PM-4PM','Computer Graphics',0),
        ('Mr. Hassan Raza','Lecturer','hassan.raza@mail.au.edu.pk','Ext.308','308','Tue,Thu 11AM-1PM','Unity, Game Programming',0),
        ('Ms. Ayesha Malik','Lecturer','ayesha.malik@mail.au.edu.pk','Ext.310','310','Mon-Thu 3PM-5PM','Game Design, UX',0),
        ('Mr. Bilal Ahmed','Lecturer','bilal.ahmed@mail.au.edu.pk','Ext.312','312','Mon,Wed 10AM-12PM','3D Modeling, Blender',0),
        ('Mr. Usman Khan','Lecturer','usman.khan@mail.au.edu.pk','Ext.315','315','Tue,Thu,Sat 9AM-11AM','Unreal Engine, C++',0),
    ]
    for f in fac:
        c.execute("INSERT OR IGNORE INTO faculty (name,designation,email,phone,room,office_hours,specialization,is_hod) VALUES (?,?,?,?,?,?,?,?)", f)
    conn.commit(); conn.close()
    print("Database initialized")

def hash_password(p): return hashlib.sha256(p.encode()).hexdigest()

def login_required(f):
    @wraps(f)
    def decorated(*a,**k):
        if 'user_id' not in session: return redirect(url_for('login'))
        return f(*a,**k)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*a,**k):
        if 'user_id' not in session or session.get('role')!='admin':
            flash('Admin access required.','error')
            return redirect(url_for('login'))
        return f(*a,**k)
    return decorated

def get_fallback(msg):
    m = msg.lower()
    if any(w in m for w in ['exam','test','mid','final']): return "Try: 'When are midterms?' or 'Final exam schedule'"
    if any(w in m for w in ['fee','pay','money']): return "Try: 'Fee structure' or 'Fee deadline'"
    if any(w in m for w in ['teacher','faculty','sir']): return "Try: 'Faculty list' or 'Teacher office timings'"
    return ("I'm not sure I understood. I can help with:\n\n"
            "🎮 Department info | 👩‍🏫 Faculty | 📅 Timetable\n"
            "📝 Exams | 💰 Fees | 🎓 Admissions\n"
            "🏆 Scholarships | 🖥️ Labs | 💡 FYP ideas\n\n"
            "Please rephrase or use the quick buttons below!")

def get_response(user_message, session_id='anon'):
    if model is None: return get_fallback(user_message),'fallback',0.0
    processed = preprocess_text(user_message)
    try:
        probs = model.predict_proba([processed])[0]
        classes = model.classes_
        max_idx = probs.argmax()
        confidence = float(probs[max_idx])
        predicted = classes[max_idx]
        if confidence < 0.15:
            response,intent = get_fallback(user_message),'unknown'
        else:
            for intent_obj in intents_data['intents']:
                if intent_obj['tag'] == predicted:
                    response = random.choice(intent_obj['responses'])
                    intent = predicted
                    break
            else:
                response,intent = get_fallback(user_message),'unknown'
    except Exception as e:
        print(f"Prediction error: {e}")
        response,intent,confidence = get_fallback(user_message),'error',0.0
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO chat_logs (session_id,user_message,bot_response,intent,confidence) VALUES (?,?,?,?,?)",
                  (session_id,user_message,response,intent,confidence))
        conn.commit(); conn.close()
    except: pass
    return response,intent,confidence

@app.route('/')
def index(): return render_template('index.html')

@app.route('/chat')
def chat(): return render_template('chat.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username','').strip()
        password = request.form.get('password','').strip()
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT id,username,role,name FROM users WHERE username=? AND password=?",
                  (username,hash_password(password)))
        user = c.fetchone(); conn.close()
        if user:
            session['user_id'] = user[0]; session['username'] = user[1]
            session['role'] = user[2]; session['name'] = user[3]
            return redirect(url_for('admin_dashboard') if user[2]=='admin' else url_for('chat'))
        flash('Invalid credentials.','error')
    return render_template('login.html')

@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('index'))

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.get_json()
    if not data or not data.get('message','').strip():
        return jsonify({'error':'No message'}),400
    sid = session.setdefault('session_id', secrets.token_hex(8))
    response,intent,confidence = get_response(data['message'].strip(), sid)
    return jsonify({'response':response,'intent':intent,'confidence':round(confidence*100,1),
                    'timestamp':datetime.now().strftime('%I:%M %p')})

@app.route('/api/announcements')
def api_announcements():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id,title,content,category,created_at FROM announcements WHERE is_active=1 ORDER BY created_at DESC LIMIT 10")
    rows = c.fetchall(); conn.close()
    return jsonify([{'id':r[0],'title':r[1],'content':r[2],'category':r[3],'date':r[4]} for r in rows])

@app.route('/api/faculty')
def api_faculty():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT name,designation,email,room,office_hours,specialization,is_hod FROM faculty ORDER BY is_hod DESC")
    rows = c.fetchall(); conn.close()
    keys = ['name','designation','email','room','office_hours','specialization','is_hod']
    return jsonify([dict(zip(keys,r)) for r in rows])

@app.route('/admin')
@admin_required
def admin_dashboard():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM chat_logs"); total_chats = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM users"); total_users = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM announcements WHERE is_active=1"); active_ann = c.fetchone()[0]
    c.execute("SELECT intent,COUNT(*) as cnt FROM chat_logs GROUP BY intent ORDER BY cnt DESC LIMIT 5"); top_intents = c.fetchall()
    c.execute("SELECT user_message,bot_response,timestamp FROM chat_logs ORDER BY timestamp DESC LIMIT 10"); recent_logs = c.fetchall()
    conn.close()
    return render_template('admin/dashboard.html', total_chats=total_chats, total_users=total_users,
                           active_announcements=active_ann, top_intents=top_intents, recent_logs=recent_logs)

@app.route('/admin/announcements', methods=['GET','POST'])
@admin_required
def admin_announcements():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if request.method == 'POST':
        action = request.form.get('action')
        if action=='add':
            c.execute("INSERT INTO announcements (title,content,category,created_by) VALUES (?,?,?,?)",
                      (request.form['title'],request.form['content'],request.form.get('category','general'),session['username']))
        elif action=='delete':
            c.execute("UPDATE announcements SET is_active=0 WHERE id=?", (request.form['id'],))
        conn.commit()
    c.execute("SELECT id,title,content,category,created_at FROM announcements WHERE is_active=1 ORDER BY created_at DESC")
    announcements = c.fetchall(); conn.close()
    return render_template('admin/announcements.html', announcements=announcements)

@app.route('/admin/faculty', methods=['GET','POST'])
@admin_required
def admin_faculty():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    if request.method == 'POST':
        action = request.form.get('action')
        if action=='add':
            c.execute("INSERT INTO faculty (name,designation,email,phone,room,office_hours,specialization) VALUES (?,?,?,?,?,?,?)",
                      (request.form['name'],request.form['designation'],request.form['email'],
                       request.form['phone'],request.form['room'],request.form['office_hours'],request.form['specialization']))
        elif action=='delete':
            c.execute("DELETE FROM faculty WHERE id=?", (request.form['id'],))
        conn.commit()
    c.execute("SELECT * FROM faculty ORDER BY is_hod DESC")
    faculty = c.fetchall(); conn.close()
    return render_template('admin/faculty.html', faculty=faculty)

@app.route('/admin/logs')
@admin_required
def admin_logs():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT user_message,bot_response,intent,confidence,timestamp FROM chat_logs ORDER BY timestamp DESC LIMIT 100")
    logs = c.fetchall(); conn.close()
    return render_template('admin/logs.html', logs=logs)

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  CGD HELP DESK - Starting...")
    print("="*60)
    init_db()
    if not load_model():
        print("Training model...")
        os.system('python train_model.py')
        load_model()
    print("Server: http://localhost:5000")
    print("Admin: admin / admin123")
    app.run(debug=True, host='0.0.0.0', port=5000)
