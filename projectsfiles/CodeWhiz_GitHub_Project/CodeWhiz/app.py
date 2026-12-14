import streamlit as st
from datetime import datetime, date
import pandas as pd

from database import (
    init_db,
    add_session,
    get_all_sessions,
    update_session,
    delete_session,
    get_weekly_goal,
    set_weekly_goal,
    seed_sample_data,
)
from habit_analysis import (
    compute_summary_metrics,
    create_daily_trend_chart,
    create_language_breakdown_chart,
    sessions_to_dataframe,
)

# -----------------------------------------------------------------------------
# Page Configuration & Initialization
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="CodeWhiz | Coding Habit Monitor",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

# -----------------------------------------------------------------------------
# Custom Aesthetic UI/UX Styling (Dark Glassmorphism + Cyan/Indigo Accents)
# -----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Main app background */
    .stApp {
        background: radial-gradient(circle at top right, #16223D 0%, #0B1120 48%, #070B14 100%);
        color: #F8FAFC;
    }

    /* Sidebar glass surface */
    section[data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.88);
        border-right: 1px solid rgba(56, 189, 248, 0.15);
        backdrop-filter: blur(14px);
    }

    /* Hero header card */
    .hero-banner {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.78) 0%, rgba(15, 23, 42, 0.92) 100%);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 18px;
        padding: 1.5rem 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(56, 189, 248, 0.14);
        color: #38BDF8;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        border: 1px solid rgba(56, 189, 248, 0.3);
        margin-bottom: 0.6rem;
        letter-spacing: 0.04em;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        background: linear-gradient(90deg, #F8FAFC 0%, #38BDF8 55%, #818CF8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-subtitle {
        color: #94A3B8;
        font-size: 0.95rem;
        margin-top: 0.35rem;
        margin-bottom: 0;
    }

    /* Glassmorphism KPI Metric Cards */
    .kpi-card {
        background: rgba(19, 28, 49, 0.75);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 16px;
        padding: 1.2rem 1.35rem;
        transition: transform 0.2s ease, border-color 0.2s ease;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.22);
        height: 100%;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
        border-color: rgba(56, 189, 248, 0.45);
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94A3B8;
        margin-bottom: 0.45rem;
    }
    .kpi-value {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.85rem;
        font-weight: 700;
        color: #F8FAFC;
        line-height: 1.15;
    }
    .kpi-sub {
        font-size: 0.8rem;
        color: #38BDF8;
        margin-top: 0.4rem;
        font-weight: 500;
    }

    /* Section Containers */
    .glass-panel {
        background: rgba(19, 28, 49, 0.68);
        border: 1px solid rgba(148, 163, 184, 0.14);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1.25rem;
    }

    /* Progress bar accent */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #38BDF8 0%, #818CF8 100%);
        border-radius: 999px;
    }

    /* Primary Button Polish */
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #0284C7 0%, #4F46E5 100%);
        border: none;
        color: #FFFFFF;
        font-weight: 600;
        border-radius: 10px;
        padding: 0.55rem 1.25rem;
        transition: opacity 0.2s ease;
    }
    .stButton > button[kind="primary"]:hover {
        opacity: 0.92;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Sidebar Navigation & Weekly Goal Controls
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚡ CodeWhiz")
    st.caption("Coding Habit Monitor • Python PBL")
    st.divider()

    page = st.radio(
        "Navigation",
        ["📊 Progress Dashboard", "➕ Add Coding Session", "📚 Session History & Edit"],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("#### 🎯 Weekly Target")
    current_goal = get_weekly_goal()
    new_goal = st.number_input(
        "Weekly Goal (minutes)",
        min_value=30,
        max_value=5000,
        value=current_goal,
        step=30,
    )
    if new_goal != current_goal:
        if st.button("Update Goal", use_container_width=True):
            ok, msg = set_weekly_goal(int(new_goal))
            if ok:
                st.success(msg)
                st.rerun()

    st.divider()
    st.markdown("#### 🧪 Quick Demo Data")
    st.caption("Populate sample sessions to preview analytics.")
    if st.button("Load Sample Sessions", use_container_width=True):
        added = seed_sample_data()
        st.success(f"Added {added} sample sessions!")
        st.rerun()

    st.divider()
    st.markdown(
        "<div style='font-size:0.78rem; color:#64748B;'>"
        "<b>Developer:</b> K. Tejaswini (25X05A6206)<br>"
        "<b>Guide:</b> Mr. Praveen<br>"
        "<b>Dept. of Cybersecurity, NRCM</b>"
        "</div>",
        unsafe_allow_html=True,
    )

# -----------------------------------------------------------------------------
# Header Banner
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-badge">PYTHON • SQLITE • STREAMLIT • ANALYTICS</div>
        <h1 class="hero-title">CodeWhiz — Coding Habit Monitor</h1>
        <p class="hero-subtitle">Track daily programming sessions, visualize consistency streaks, and achieve your weekly coding goals.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

sessions = get_all_sessions()
weekly_goal = get_weekly_goal()
metrics = compute_summary_metrics(sessions, weekly_goal)

# =============================================================================
# VIEW 1: PROGRESS DASHBOARD
# =============================================================================
if page == "📊 Progress Dashboard":
    # Top 4 Glass KPI Cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Total Practice Time</div>
                <div class="kpi-value">{metrics['total_minutes']} <span style="font-size:1rem;color:#94A3B8;">min</span></div>
                <div class="kpi-sub">≈ {metrics['total_hours']} hours across {metrics['total_sessions']} sessions</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Active Coding Days</div>
                <div class="kpi-value">{metrics['active_days']} <span style="font-size:1rem;color:#94A3B8;">days</span></div>
                <div class="kpi-sub">Avg {metrics['avg_session_minutes']} min / session</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Current Streak</div>
                <div class="kpi-value">🔥 {metrics['current_streak']} <span style="font-size:1rem;color:#94A3B8;">days</span></div>
                <div class="kpi-sub">Best streak: {metrics['longest_streak']} days</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Top Language</div>
                <div class="kpi-value" style="font-size:1.55rem;">{metrics['top_language']}</div>
                <div class="kpi-sub">Primary focus area</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Weekly Goal Progress Section
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    g_col1, g_col2 = st.columns([3, 1])
    with g_col1:
        st.markdown("#### 🎯 Weekly Goal Progress")
        st.caption(
            f"Completed **{metrics['weekly_minutes']} min** out of **{metrics['weekly_goal_minutes']} min** target this week."
        )
    with g_col2:
        st.markdown(
            f"<div style='text-align:right; font-family:JetBrains Mono,monospace; font-size:1.5rem; font-weight:700; color:#38BDF8;'>"
            f"{metrics['weekly_progress_pct']}%</div>",
            unsafe_allow_html=True,
        )
    st.progress(metrics["weekly_progress_pct"] / 100.0)
    st.markdown("</div>", unsafe_allow_html=True)

    # Visual Charts Row
    if not sessions:
        st.info(
            "No coding sessions recorded yet. Head over to **➕ Add Coding Session** or click **Load Sample Sessions** in the sidebar to see your dashboard come alive!"
        )
    else:
        chart_col1, chart_col2 = st.columns([1.45, 1])
        with chart_col1:
            st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
            fig_trend = create_daily_trend_chart(sessions, days=14)
            st.pyplot(fig_trend, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with chart_col2:
            st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
            fig_lang = create_language_breakdown_chart(sessions)
            if fig_lang:
                st.pyplot(fig_lang, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        # Recent Sessions Preview
        st.markdown("#### 🕒 Recent Coding Activity")
        df_recent = sessions_to_dataframe(sessions[:5])[
            ["session_date", "programming_language", "topic", "duration_minutes", "notes"]
        ].rename(
            columns={
                "session_date": "Date",
                "programming_language": "Language",
                "topic": "Topic Practiced",
                "duration_minutes": "Duration (min)",
                "notes": "Session Notes",
            }
        )
        st.dataframe(df_recent, use_container_width=True, hide_index=True)

# =============================================================================
# VIEW 2: ADD CODING SESSION
# =============================================================================
elif page == "➕ Add Coding Session":
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.markdown("### ➕ Log a New Coding Session")
    st.caption("Record your daily programming practice to update your streaks and analytics.")

    LANGUAGES = [
        "Python",
        "C++",
        "C",
        "Java",
        "JavaScript",
        "SQL",
        "HTML / CSS",
        "Linux / Bash",
        "Other",
    ]

    with st.form("add_session_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            session_date = st.date_input("Practice Date", value=date.today(), max_value=date.today())
            selected_lang = st.selectbox("Programming Language", LANGUAGES)
            custom_lang = ""
            if selected_lang == "Other":
                custom_lang = st.text_input("Specify Language", placeholder="e.g., Rust, Go, Kotlin")
        with col2:
            duration_minutes = st.number_input(
                "Duration (minutes)", min_value=1, max_value=1440, value=60, step=5
            )
            topic = st.text_input(
                "Topic / Concept Practiced *",
                placeholder="e.g., Binary Search Trees, SQLite CRUD, Socket Programming",
            )

        notes = st.text_area(
            "Session Notes (Optional)",
            placeholder="Key takeaways, problems solved, bugs fixed, or next steps...",
            height=100,
        )

        submitted = st.form_submit_button("Save Coding Session", type="primary", use_container_width=True)
        if submitted:
            final_lang = custom_lang.strip() if selected_lang == "Other" else selected_lang
            success, message = add_session(
                session_date=session_date.strftime("%Y-%m-%d"),
                duration_minutes=int(duration_minutes),
                programming_language=final_lang,
                topic=topic,
                notes=notes,
            )
            if success:
                st.success(f"✅ {message}")
                st.balloons()
            else:
                st.error(f"⚠️ {message}")
    st.markdown("</div>", unsafe_allow_html=True)

# =============================================================================
# VIEW 3: SESSION HISTORY & CRUD MANAGEMENT
# =============================================================================
elif page == "📚 Session History & Edit":
    st.markdown("### 📚 Complete Session History")
    if not sessions:
        st.info("No coding sessions available yet. Add a session to view and manage your history.")
    else:
        df = sessions_to_dataframe(sessions)

        # Filter Controls
        f_col1, f_col2, f_col3 = st.columns([1.2, 1.5, 1])
        with f_col1:
            lang_options = ["All Languages"] + sorted(df["programming_language"].unique().tolist())
            filter_lang = st.selectbox("Filter by Language", lang_options)
        with f_col2:
            search_topic = st.text_input("Search Topic or Notes", placeholder="Type keyword...")
        with f_col3:
            csv_data = df[
                ["session_id", "session_date", "duration_minutes", "programming_language", "topic", "notes"]
            ].to_csv(index=False).encode("utf-8")
            st.markdown("<br>", unsafe_allow_html=True)
            st.download_button(
                label="⬇️ Export CSV",
                data=csv_data,
                file_name="codewhiz_sessions.csv",
                mime="text/csv",
                use_container_width=True,
            )

        filtered_df = df.copy()
        if filter_lang != "All Languages":
            filtered_df = filtered_df[filtered_df["programming_language"] == filter_lang]
        if search_topic.strip():
            q = search_topic.strip().lower()
            filtered_df = filtered_df[
                filtered_df["topic"].str.lower().str.contains(q, na=False)
                | filtered_df["notes"].str.lower().str.contains(q, na=False)
            ]

        display_df = filtered_df[
            ["session_id", "session_date", "programming_language", "topic", "duration_minutes", "notes"]
        ].rename(
            columns={
                "session_id": "ID",
                "session_date": "Date",
                "programming_language": "Language",
                "topic": "Topic",
                "duration_minutes": "Minutes",
                "notes": "Notes",
            }
        )
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        st.divider()
        st.markdown("#### ✏️ Update or Delete a Session Record")
        session_map = {
            f"#{row['session_id']} | {row['session_date']} — {row['programming_language']} ({row['topic']})": row
            for row in sessions
        }
        selected_label = st.selectbox("Select Session to Manage", list(session_map.keys()))
        target = session_map[selected_label]

        with st.form("edit_session_form"):
            e_col1, e_col2 = st.columns(2)
            with e_col1:
                edit_date = st.date_input(
                    "Date", value=datetime.strptime(target["session_date"], "%Y-%m-%d").date()
                )
                edit_lang = st.text_input("Programming Language", value=target["programming_language"])
            with e_col2:
                edit_dur = st.number_input(
                    "Duration (minutes)", min_value=1, max_value=1440, value=int(target["duration_minutes"])
                )
                edit_topic = st.text_input("Topic", value=target["topic"])

            edit_notes = st.text_area("Notes", value=target["notes"] or "")

            b_col1, b_col2 = st.columns(2)
            with b_col1:
                update_btn = st.form_submit_button("💾 Save Changes", type="primary", use_container_width=True)
            with b_col2:
                delete_btn = st.form_submit_button("🗑️ Delete Session", use_container_width=True)

            if update_btn:
                ok, msg = update_session(
                    session_id=target["session_id"],
                    session_date=edit_date.strftime("%Y-%m-%d"),
                    duration_minutes=int(edit_dur),
                    programming_language=edit_lang,
                    topic=edit_topic,
                    notes=edit_notes,
                )
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

            if delete_btn:
                ok, msg = delete_session(target["session_id"])
                if ok:
                    st.warning(msg)
                    st.rerun()
                else:
                    st.error(msg)
