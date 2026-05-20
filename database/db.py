"""
CGD Help Desk - Database Module
=================================
SQLite database setup, schema, and helper functions.
"""

import sqlite3
import hashlib
import datetime
import os

DB_PATH = 'database/cgd_helpdesk.db'


def get_db():
    """Get database connection"""
    os.makedirs('database', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()


def init_db():
    """Initialize database with schema and sample data"""
    conn = get_db()
    cursor = conn.cursor()

    # ── USERS TABLE ──────────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            role TEXT DEFAULT 'student',
            full_name TEXT,
            student_id TEXT,
            semester INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    ''')

    # ── FACULTY TABLE ─────────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS faculty (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            designation TEXT,
            specialization TEXT,
            email TEXT,
            phone TEXT,
            office_room TEXT,
            office_hours TEXT,
            bio TEXT,
            image_url TEXT,
            is_hod INTEGER DEFAULT 0
        )
    ''')

    # ── ANNOUNCEMENTS TABLE ───────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT DEFAULT 'general',
            priority TEXT DEFAULT 'normal',
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    ''')

    # ── CHAT LOGS TABLE ───────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            user_id INTEGER,
            user_message TEXT NOT NULL,
            bot_response TEXT NOT NULL,
            intent TEXT,
            confidence REAL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    # ── FAQS TABLE ────────────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS faqs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            category TEXT DEFAULT 'general',
            views INTEGER DEFAULT 0,
            helpful_votes INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # ── COURSES TABLE ─────────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            credit_hours INTEGER,
            semester INTEGER,
            instructor TEXT,
            description TEXT,
            is_elective INTEGER DEFAULT 0,
            prerequisites TEXT
        )
    ''')

    # ── EVENTS TABLE ──────────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            event_date DATE,
            event_time TEXT,
            venue TEXT,
            category TEXT,
            registration_link TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()

    # ── SEED SAMPLE DATA ──────────────────────────────────────
    _seed_users(cursor)
    _seed_faculty(cursor)
    _seed_announcements(cursor)
    _seed_faqs(cursor)
    _seed_courses(cursor)
    _seed_events(cursor)

    conn.commit()
    conn.close()
    print("✅ Database initialized with sample data")


def _seed_users(cursor):
    users = [
        ('faran', hash_password('faran123'), 'admin@cgd.au.edu.pk', 'admin', 'System Admin', None, None),
        ('student1', hash_password('student123'), 's2021cgd001@mail.au.edu.pk', 'student', 'Ali Hassan', '2021-CGD-001', 5),
        ('student2', hash_password('student123'), 's2022cgd015@mail.au.edu.pk', 'student', 'Sara Ahmed', '2022-CGD-015', 3),
    ]
    for user in users:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO users (username, password, email, role, full_name, student_id, semester)
                VALUES (?,?,?,?,?,?,?)
            ''', user)
        except:
            pass


def _seed_faculty(cursor):
    faculty_data = [
        ('Dr. Hameed Ur Rehman', 'Head of Department / Associate Professor',
 'Game Development, Computer Graphics, Artificial Intelligence',
 'hameed.rehman@mail.au.edu.pk', '+92-51-9262705', 'Room 301',
 'Mon-Fri: 10AM-12PM, 2PM-4PM',
 'PhD in Computer Science with extensive experience in game development, AI, and computer graphics research.',
 None, 1),
        ('Dr. Noman', 'Associate Professor',
         'Computer Graphics, Rendering Algorithms, Visual Effects',
         'noman@mail.au.edu.pk', '+92-51-9262708', 'Room 302',
         'Tue-Thu: 11AM-1PM',
         'PhD in Computer Graphics. Specializes in real-time rendering and shader development.',
         None, 0),
        ('Mr. Saad Zafar', 'Assistant Professor',
         'Game Programming, C++, Unity Development',
         'saad.zafar@mail.au.edu.pk', '+92-51-9262709', 'Room 303',
         'Mon-Fri: 2PM-4PM',
         'MS in Software Engineering. 6 years industry experience in game development studios.',
         None, 0),
        ('Ms. Tanveer Fatima', 'Assistant Professor',
         'UI/UX Design, Game Interface Design, Human-Computer Interaction',
         'tanveer.fatima@mail.au.edu.pk', '+92-51-9262710', 'Room 205',
         'Mon-Wed: 3PM-5PM',
         'MS in Human-Computer Interaction. Expert in user experience design for interactive systems.',
         None, 0),
        ('Mr. Usman ', 'Lecturer',
         'Unity Engine, Unreal Engine 5, Mobile Game Development',
         'usman.tariq@mail.au.edu.pk', '+92-51-9262711', 'Room 206',
         'Tue-Thu-Fri: 10AM-12PM',
         'BS CGD alumni. Professional Unity/Unreal developer with 4 published games.',
         None, 0),
        ('Ms. Fatima Zahra', 'Lecturer',
         '3D Modeling, Animation, Blender, Maya, Substance Painter',
         'fatima.zahra@mail.au.edu.pk', '+92-51-9262712', 'Room 207',
         'Mon-Thu: 1PM-3PM',
         'MS in Computer Animation from COMSATS. Freelance 3D artist with 5+ years experience.',
         None, 0),
        ('Mr. Waqas ', 'Lecturer',
         'AI for Games, Machine Learning, Pathfinding Algorithms',
         'waqas.raza@mail.au.edu.pk', '+92-51-9262713', 'Room 208',
         'Wed-Fri: 2PM-4PM',
         'MS in Artificial Intelligence. Researches reinforcement learning applications in games.',
         None, 0),
        ('Ms. Sana Perveen', 'Lecturer',
         'Game Design Theory, Narrative Design, Level Design',
         'sana.perveen@mail.au.edu.pk', '+92-51-9262714', 'Room 209',
         'Mon-Tue-Thu: 9AM-11AM',
         'MS in Game Design. Published game designer with 3 commercial titles.',
         None, 0),
    ]
    for f in faculty_data:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO faculty
                (name, designation, specialization, email, phone, office_room, office_hours, bio, image_url, is_hod)
                VALUES (?,?,?,?,?,?,?,?,?,?)
            ''', f)
        except:
            pass


def _seed_announcements(cursor):
    announcements = [
        ('Midterm Exams - Fall 2024', 'Midterm exams will be held from November 4-8, 2024. Datesheet has been uploaded to the student portal.', 'exam', 'high', 'admin'),
        ('CGD Game Jam 2024 Registration Open!', 'Register now for the 48-hour CGD Game Jam happening November 15-17. Prize pool: PKR 50,000! Register at portal.au.edu.pk', 'event', 'high', 'admin'),
        ('Fee Submission Deadline', 'Last date for fee submission without fine: September 30, 2024. Late submissions will incur PKR 500/day fine.', 'fee', 'high', 'admin'),
        ('New Lab Equipment Installed', 'Lab 3 (VR Lab) now has 5 new Meta Quest 3 headsets. Booking available through the student portal.', 'lab', 'normal', 'admin'),
        ('Guest Lecture: AAA Game Development', 'Join us for a special guest lecture by an Ubisoft developer on January 28, 2025. All students welcome!', 'event', 'normal', 'admin'),
        ('Scholarship Applications Open', 'Need-based and merit scholarship applications for Spring 2025 are now open. Visit Student Affairs Office.', 'scholarship', 'high', 'admin'),
    ]
    for a in announcements:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO announcements (title, content, category, priority, created_by)
                VALUES (?,?,?,?,?)
            ''', a)
        except:
            pass


def _seed_faqs(cursor):
    faqs = [
        ('How do I check my attendance?', 'Login to the student portal at portal.au.edu.pk → My Courses → Attendance. Attendance is updated weekly.', 'academic'),
        ('What is the minimum attendance required?', 'Minimum 75% attendance is required per course. Below 75% results in DT (Detained) and you cannot appear in finals.', 'academic'),
        ('How do I apply for a scholarship?', 'Visit the Student Affairs Office (Room 108) or download the form from the portal. Submit before the 1st week of semester.', 'financial'),
        ('Where are the CGD labs located?', 'CGD Labs are in the CGD Block: Lab 1 (Ground Floor), Lab 2 (1st Floor), Lab 3 - VR Lab (2nd Floor).', 'facilities'),
        ('When does the semester start?', 'Fall semester starts in September and Spring semester starts in February. Check the academic calendar on the portal.', 'academic'),
        ('How do I apply for leave?', 'Download the leave form from portal, fill it, attach supporting documents, and submit to your class coordinator.', 'academic'),
        ('What is the fee for BS CGD?', 'Total fee per semester is approximately PKR 109,500 including tuition, lab, and other fees.', 'financial'),
        ('Who can I contact for academic issues?', 'Contact your class coordinator first, then the department secretary at Room 305, or email cgd@mail.au.edu.pk', 'general'),
    ]
    for faq in faqs:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO faqs (question, answer, category)
                VALUES (?,?,?)
            ''', faq)
        except:
            pass


def _seed_courses(cursor):
    courses = [
        ('CGD101', 'Programming Fundamentals', 3, 1, 'Mr. Bilal Ahmed', 'Introduction to programming using C++', 0, None),
        ('CGD102', 'Calculus and Analytical Geometry', 3, 1, 'Dr. Math Faculty', 'Calculus for game development', 0, None),
        ('CGD201', 'Object Oriented Programming', 3, 2, 'Mr. Bilal Ahmed', 'OOP concepts using C++/C#', 0, 'CGD101'),
        ('CGD301', 'Computer Graphics I', 3, 3, 'Dr. Sarah Khan', 'OpenGL fundamentals, rasterization', 0, 'CGD201'),
        ('CGD302', 'Game Engine Architecture', 3, 4, 'Dr. Abuzar Royesh', 'Engine internals, ECS, rendering pipelines', 0, 'CGD301'),
        ('CGD401', 'AI for Games', 3, 5, 'Mr. Hassan Raza', 'Pathfinding, behavior trees, ML agents', 0, 'CGD302'),
        ('CGD402', 'Shader Programming', 3, 5, 'Dr. Sarah Khan', 'HLSL/GLSL, vertex and pixel shaders', 0, 'CGD301'),
        ('CGD501', 'VR/AR Development', 3, 6, 'Mr. Usman Tariq', 'Unity XR Toolkit, Meta Quest development', 0, 'CGD302'),
        ('CGD601', 'FYP I', 3, 7, 'Various', 'Final Year Project - Part 1', 0, None),
        ('CGD602', 'FYP II', 3, 8, 'Various', 'Final Year Project - Part 2', 0, 'CGD601'),
        ('CGD-E01', 'Advanced Game AI', 3, 6, 'Mr. Hassan Raza', 'Neural networks, RL in games', 1, 'CGD401'),
        ('CGD-E02', 'Game Analytics', 3, 7, 'Ms. Sana Perveen', 'Player behavior analytics, monetization', 1, None),
        ('CGD-E03', 'Esports Management', 3, 7, 'External Expert', 'Tournament organization, esports business', 1, None),
    ]
    for c in courses:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO courses
                (code, name, credit_hours, semester, instructor, description, is_elective, prerequisites)
                VALUES (?,?,?,?,?,?,?,?)
            ''', c)
        except:
            pass


def _seed_events(cursor):
    events = [
        ('CGD Game Jam 2024', '48-hour game development competition. Build a game from scratch! Theme announced at start.', '2024-11-15', '6:00 PM', 'Lab 1 & 2, CGD Block', 'competition', 'portal.au.edu.pk/gamejam', 1),
        ('AI in Games Workshop', 'Hands-on workshop covering AI techniques in Unity: behavior trees, pathfinding, ML agents.', '2024-11-22', '9:00 AM', 'Room 204', 'workshop', None, 1),
        ('3D Character Modeling in Blender', 'Learn professional 3D character creation workflow from scratch.', '2024-12-08', '10:00 AM', 'Lab 2', 'workshop', None, 1),
        ('Inter-University Gaming Championship', 'Compete against students from NUST, FAST, COMSATS in Valorant, PUBG, and FIFA 25.', '2024-12-05', '9:00 AM', 'Air University Campus', 'competition', 'portal.au.edu.pk/esports', 1),
        ('FYP Showcase 2025', 'Final year project exhibition. See the amazing games built by CGD graduates!', '2025-01-20', '10:00 AM', 'Main Hall, AU', 'showcase', None, 1),
        ('Guest Lecture: AAA Game Development', 'Special lecture by a senior developer from Ubisoft on AAA game production pipeline.', '2025-01-28', '2:00 PM', 'Auditorium, AU', 'lecture', None, 1),
    ]
    for e in events:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO events
                (title, description, event_date, event_time, venue, category, registration_link, is_active)
                VALUES (?,?,?,?,?,?,?,?)
            ''', e)
        except:
            pass


# ─── HELPER FUNCTIONS ────────────────────────────────────────────────────────

def log_chat(session_id, user_id, user_message, bot_response, intent, confidence):
    conn = get_db()
    conn.execute('''
        INSERT INTO chat_logs (session_id, user_id, user_message, bot_response, intent, confidence)
        VALUES (?,?,?,?,?,?)
    ''', (session_id, user_id, user_message, bot_response, intent, confidence))
    conn.commit()
    conn.close()


def get_announcements(limit=5):
    conn = get_db()
    rows = conn.execute('''
        SELECT * FROM announcements WHERE is_active=1
        ORDER BY priority DESC, created_at DESC LIMIT ?
    ''', (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_events(limit=6):
    conn = get_db()
    rows = conn.execute('''
        SELECT * FROM events WHERE is_active=1
        ORDER BY event_date ASC LIMIT ?
    ''', (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_faculty():
    conn = get_db()
    rows = conn.execute('SELECT * FROM faculty ORDER BY is_hod DESC, id ASC').fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_chat_stats():
    conn = get_db()
    total = conn.execute('SELECT COUNT(*) FROM chat_logs').fetchone()[0]
    today = conn.execute(
        "SELECT COUNT(*) FROM chat_logs WHERE DATE(timestamp)=DATE('now')"
    ).fetchone()[0]
    top_intents = conn.execute('''
        SELECT intent, COUNT(*) as count FROM chat_logs
        GROUP BY intent ORDER BY count DESC LIMIT 5
    ''').fetchall()
    conn.close()
    return {
        'total_chats': total,
        'today_chats': today,
        'top_intents': [dict(r) for r in top_intents]
    }


def authenticate_user(username, password):
    conn = get_db()
    user = conn.execute(
        'SELECT * FROM users WHERE username=? AND password=?',
        (username, hash_password(password))
    ).fetchone()
    if user:
        conn.execute(
            "UPDATE users SET last_login=CURRENT_TIMESTAMP WHERE id=?",
            (user['id'],)
        )
        conn.commit()
    conn.close()
    return dict(user) if user else None


if __name__ == '__main__':
    init_db()
    print("Database ready!")
