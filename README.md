# 🎮 CGD Help Desk — AI Chatbot
### Department of Computer Games Development | Air University Islamabad

---

## 📁 Project Structure

```
cgd_chatbot/
├── app.py                  # Flask backend (main server)
├── train_model.py          # NLP model training script
├── setup.py                # One-click setup script
├── requirements.txt        # Python dependencies
├── README.md               # This file
│
├── data/
│   └── intents.json        # All chatbot intents & responses (25+ categories)
│
├── models/
│   ├── cgd_chatbot_model.pkl    # Trained AI model (auto-generated)
│   └── intents_data.pkl         # Serialized intent data (auto-generated)
│
├── database/
│   └── cgd_helpdesk.db     # SQLite database (auto-generated)
│
├── templates/
│   ├── index.html          # Landing page
│   ├── chat.html           # Chat interface
│   ├── login.html          # Login page
│   └── admin/
│       ├── dashboard.html  # Admin dashboard
│       ├── announcements.html
│       ├── faculty.html
│       └── logs.html
│
└── static/
    ├── css/
    │   └── style.css       # Complete stylesheet (dark/light theme)
    └── js/
        └── chatbot.js      # Frontend chat logic
```

---

## 🚀 Quick Start (3 Steps)

### Step 1 — Install Python (if not installed)
Download Python 3.10+ from: https://www.python.org/downloads/

### Step 2 — Setup the project
Open terminal/command prompt in the `cgd_chatbot` folder:
```bash
python setup.py
```
This automatically:
- Installs all dependencies (Flask, scikit-learn, numpy)
- Trains the AI model
- Initializes the database

### Step 3 — Run the server
```bash
python app.py
```

### Open in browser:
| URL | Description |
|-----|-------------|
| http://localhost:5000 | Landing Page |
| http://localhost:5000/chat | AI Chatbot |
| http://localhost:5000/admin | Admin Panel |
| http://localhost:5000/login | Login Page |

**Admin credentials:** `admin` / `admin123`

---

## 🔧 Manual Installation (alternative)

```bash
# Install dependencies
pip install flask scikit-learn numpy

# Train the AI model
python train_model.py

# Start the server
python app.py
```

---

## 🤖 AI & NLP Features

| Feature | Implementation |
|---------|---------------|
| Intent Classification | Logistic Regression (TF-IDF) |
| Text Preprocessing | Tokenization, Stopword removal, Synonym mapping |
| Spelling Correction | Dictionary-based corrections |
| Urdu Support | Romanized Urdu stopwords & synonyms |
| Language | English + Urdu-mixed (Hinglish) |
| Confidence Threshold | 15% minimum for valid classification |
| Fallback | Smart keyword-based fallback responses |

### Models Evaluated:
1. **Logistic Regression** ← Best (selected automatically)
2. Naive Bayes
3. Decision Tree

---

## 📊 Intent Categories (25+)

| Category | Example Queries |
|----------|----------------|
| greeting | "Hello", "Assalamualaikum", "Salam" |
| midterm_info | "Mids kab hain?", "When are midterms?" |
| final_exam | "Finals schedule", "End semester exam" |
| faculty_info | "Faculty list", "Teachers ka naam" |
| hod_info | "Who is HOD?", "HOD koun hai?" |
| office_timings | "Teacher kab milenge?", "Office hours" |
| timetable | "Class ka time", "Schedule" |
| fee_info | "Fee kitni hai?", "Fee deadline" |
| admission_info | "Admission kaise hogi?", "How to apply" |
| scholarship | "Scholarship information", "Wazifa" |
| labs_info | "Lab timings", "Game dev lab" |
| events | "Game jam", "Upcoming workshops" |
| fyp_info | "FYP guidelines", "Project ideas" |
| attendance_policy | "Attendance rules", "Kitne leaves" |
| gpa_cgpa | "GPA kaise calculate hota?", "Grading system" |
| game_engines | "Unity vs Unreal?", "Best engine" |
| elective_courses | "Which elective?", "Konsa subject" |
| internship | "Internship opportunities", "Job placement" |
| student_societies | "Gaming society", "Join club" |
| library | "Library hours", "Books" |
| degree_requirements | "Graduation requirements", "Credit hours" |
| campus_facilities | "Canteen", "Hostel", "Sports" |
| ai_resources | "AI tutorials", "Machine learning resources" |
| project_ideas | "FYP ideas", "Game project suggestions" |
| contact_info | "Phone number", "Department email" |

---

## 🔑 Admin Panel Features

- **Dashboard**: Chat statistics, top intents, recent conversations
- **Announcements**: Add/delete/categorize announcements
- **Faculty Management**: Add/remove faculty records
- **Chat Logs**: View all conversations with intent & confidence scores

---

## 🛠️ How to Customize

### Add new intents (data/intents.json):
```json
{
  "tag": "new_topic",
  "patterns": ["how do I...", "tell me about...", "kaise..."],
  "responses": ["Here is the information: ...", "Great question! ..."]
}
```
Then retrain: `python train_model.py`

### Change port:
In `app.py` last line: `app.run(debug=True, host='0.0.0.0', port=5000)`
Change `5000` to any port.

---

## 📋 Technologies Used

| Layer | Technology |
|-------|-----------|
| Frontend | HTML5, CSS3, JavaScript (Vanilla) |
| UI Framework | Bootstrap 5, Font Awesome 6 |
| Fonts | Rajdhani (display), Inter (body) |
| Backend | Python Flask 3.0 |
| AI/ML | scikit-learn, TF-IDF Vectorizer |
| Database | SQLite3 |
| Auth | SHA-256 hashing, Flask sessions |

---

## 📞 Support
- Department: cgd@au.edu.pk
- HOD: atif.sarwar@mail.au.edu.pk
- Phone: +92-51-9262557 Ext. 370
