# ⚡ CodeWhiz — Coding Habit Monitor

![Python](https://img.shields.io/badge/Python-3.10%2B-38BDF8?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Local_DB-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Analytics-150458?style=for-the-badge&logo=pandas&logoColor=white)

**CodeWhiz — Coding Habit Monitor** is an interactive, dark-mode Python application designed to help students build a disciplined programming routine. It enables learners to log daily coding sessions, track time across programming languages, monitor active streaks, and measure progress toward customizable weekly coding targets.

---

## 📋 Academic Project Information
* **Project Title:** CodeWhiz — Coding Habit Monitor
* **PBL Domain:** Python Programming
* **Submitted By:** K. Tejaswini (Roll Number: `25X05A6206`)
* **Project Guide:** Mr. Praveen
* **Department:** Department of Cybersecurity, Narsimha Reddy Engineering College (NRCM)
* **Academic Year:** 2026–2027 (III B.Tech – I Semester)

---

## ✨ Key Features
1. **Interactive Progress Dashboard:**
   * Real-time KPI cards displaying **Total Practice Time**, **Active Coding Days**, **Current & Longest Streaks**, and **Top Language**.
   * Dynamic **Weekly Goal Progress Bar** with customizable minute targets.
   * Dark-themed **Matplotlib** visualizations (14-day consistency bar chart & language breakdown donut chart).
2. **Coding Session Logger:**
   * Clean, validated form to record date, duration (minutes), programming language, topic practiced, and session notes.
3. **Complete CRUD Session History:**
   * Searchable and filterable history table with one-click **CSV Export**.
   * Inline **Update** and **Delete** workflows for maintaining accurate records.
4. **Local-First SQLite Storage:**
   * Uses parameterized SQL queries for data integrity and offline reliability.

---

## 🛠️ Tools & Technologies
* **Language:** Python 3
* **Frontend UI/UX:** Streamlit + Custom Glassmorphism CSS
* **Database:** SQLite3
* **Data Processing & Visualization:** Pandas & Matplotlib
* **Testing:** Python `unittest`

---

## 📂 Repository Structure
```text
CodeWhiz/
├── .streamlit/
│   └── config.toml          # Dark theme UI configuration
├── data/                    # Local SQLite database storage (auto-created)
├── screenshots/             # UI screenshots for documentation
├── tests/
│   └── test_codewhiz.py     # Unit tests for validation, CRUD & streak analytics
├── app.py                   # Main Streamlit web application & UI/UX
├── database.py              # SQLite schema, parameterized CRUD & input validation
├── habit_analysis.py        # Pandas summaries, streak engine & Matplotlib charts
├── requirements.txt         # Project dependencies
├── .gitignore               # Git ignore rules
└── README.md                # Project documentation
```

---

## 🗄️ Database Schema (`coding_sessions`)
| Column | Type | Description |
| :--- | :--- | :--- |
| `session_id` | `INTEGER PRIMARY KEY` | Auto-incremented unique session identifier |
| `session_date` | `TEXT NOT NULL` | Date of coding session (`YYYY-MM-DD`) |
| `duration_minutes` | `INTEGER NOT NULL` | Practice duration in minutes (`> 0`) |
| `programming_language` | `TEXT NOT NULL` | Language practiced (e.g., Python, C++, SQL) |
| `topic` | `TEXT NOT NULL` | Specific topic or problem area |
| `notes` | `TEXT` | Optional takeaways or reflections |

---

## 🚀 Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone https://github.com/<your-username>/CodeWhiz.git
   cd CodeWhiz
   ```

2. **Create and activate a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   streamlit run app.py
   ```

5. **Run unit tests:**
   ```bash
   python -m unittest discover -s tests
   ```
