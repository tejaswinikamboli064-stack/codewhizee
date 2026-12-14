from datetime import datetime, timedelta, date
from typing import List, Dict, Tuple, Optional
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates


def sessions_to_dataframe(sessions: List[Dict]) -> pd.DataFrame:
    """Convert raw session dictionaries into a clean Pandas DataFrame."""
    if not sessions:
        return pd.DataFrame(
            columns=["session_id", "session_date", "duration_minutes", "programming_language", "topic", "notes"]
        )
    df = pd.DataFrame(sessions)
    df["session_date_dt"] = pd.to_datetime(df["session_date"]).dt.date
    df["duration_minutes"] = pd.to_numeric(df["duration_minutes"], errors="coerce").fillna(0).astype(int)
    return df


def calculate_streaks(active_dates: List[date], reference_date: Optional[date] = None) -> Tuple[int, int]:
    """Calculate current active streak and longest historical streak in days."""
    if not active_dates:
        return 0, 0

    unique_sorted = sorted(set(active_dates))
    ref = reference_date or datetime.now().date()

    # Longest streak calculation
    longest = 1
    current_run = 1
    for i in range(1, len(unique_sorted)):
        if (unique_sorted[i] - unique_sorted[i - 1]).days == 1:
            current_run += 1
            longest = max(longest, current_run)
        else:
            current_run = 1

    # Current streak calculation (counts if practiced today or yesterday)
    date_set = set(unique_sorted)
    if ref in date_set:
        cursor = ref
    elif (ref - timedelta(days=1)) in date_set:
        cursor = ref - timedelta(days=1)
    else:
        return 0, longest

    current_streak = 0
    while cursor in date_set:
        current_streak += 1
        cursor -= timedelta(days=1)

    return current_streak, max(longest, current_streak)


def compute_summary_metrics(sessions: List[Dict], weekly_goal_minutes: int = 600) -> Dict:
    """Compute comprehensive habit statistics and weekly goal completion metrics."""
    df = sessions_to_dataframe(sessions)
    if df.empty:
        return {
            "total_minutes": 0,
            "total_hours": 0.0,
            "total_sessions": 0,
            "active_days": 0,
            "avg_session_minutes": 0.0,
            "current_streak": 0,
            "longest_streak": 0,
            "weekly_minutes": 0,
            "weekly_goal_minutes": weekly_goal_minutes,
            "weekly_progress_pct": 0.0,
            "top_language": "N/A",
        }

    total_minutes = int(df["duration_minutes"].sum())
    total_sessions = len(df)
    active_dates = df["session_date_dt"].tolist()
    active_days = len(set(active_dates))
    avg_session = round(total_minutes / total_sessions, 1) if total_sessions else 0.0

    current_streak, longest_streak = calculate_streaks(active_dates)

    # Current week (Monday to Sunday)
    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    weekly_df = df[(df["session_date_dt"] >= week_start) & (df["session_date_dt"] <= week_end)]
    weekly_minutes = int(weekly_df["duration_minutes"].sum())
    weekly_progress_pct = round(min((weekly_minutes / max(weekly_goal_minutes, 1)) * 100, 100.0), 1)

    lang_totals = df.groupby("programming_language")["duration_minutes"].sum()
    top_language = str(lang_totals.idxmax()) if not lang_totals.empty else "N/A"

    return {
        "total_minutes": total_minutes,
        "total_hours": round(total_minutes / 60.0, 1),
        "total_sessions": total_sessions,
        "active_days": active_days,
        "avg_session_minutes": avg_session,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "weekly_minutes": weekly_minutes,
        "weekly_goal_minutes": weekly_goal_minutes,
        "weekly_progress_pct": weekly_progress_pct,
        "top_language": top_language,
    }


def create_daily_trend_chart(sessions: List[Dict], days: int = 14) -> plt.Figure:
    """Generate a dark-themed Matplotlib bar chart of daily practice time over recent days."""
    df = sessions_to_dataframe(sessions)
    today = datetime.now().date()
    date_range = [today - timedelta(days=i) for i in range(days - 1, -1, -1)]

    if not df.empty:
        grouped = df.groupby("session_date_dt")["duration_minutes"].sum().to_dict()
    else:
        grouped = {}

    minutes = [grouped.get(d, 0) for d in date_range]

    fig, ax = plt.subplots(figsize=(8.5, 3.8), dpi=150)
    fig.patch.set_facecolor("#131C31")
    ax.set_facecolor("#131C31")

    bar_colors = ["#38BDF8" if m > 0 else "#1E293B" for m in minutes]
    bars = ax.bar(date_range, minutes, color=bar_colors, width=0.62, edgecolor="none", zorder=3)

    ax.grid(axis="y", linestyle="--", linewidth=0.6, color="#334155", alpha=0.6, zorder=0)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#334155")
    ax.spines["bottom"].set_color("#334155")

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
    plt.xticks(color="#94A3B8", fontsize=8.5)
    plt.yticks(color="#94A3B8", fontsize=8.5)
    ax.set_ylabel("Minutes Practiced", color="#CBD5E1", fontsize=9.5, fontweight="bold")
    ax.set_title(f"Daily Coding Consistency (Last {days} Days)", color="#F8FAFC", fontsize=11.5, fontweight="bold", pad=12)

    for bar, val in zip(bars, minutes):
        if val > 0:
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + max(max(minutes) * 0.03, 2),
                f"{val}m",
                ha="center",
                va="bottom",
                color="#E2E8F0",
                fontsize=7.5,
                fontweight="bold",
            )

    ax.set_ylim(0, max(max(minutes) * 1.2, 30))
    plt.tight_layout()
    return fig


def create_language_breakdown_chart(sessions: List[Dict]) -> Optional[plt.Figure]:
    """Generate a dark-themed Matplotlib donut chart showing time distribution by language."""
    df = sessions_to_dataframe(sessions)
    if df.empty:
        return None

    lang_df = (
        df.groupby("programming_language")["duration_minutes"]
        .sum()
        .sort_values(ascending=False)
    )

    palette = ["#38BDF8", "#818CF8", "#34D399", "#F472B6", "#FBBF24", "#A78BFA", "#2DD4BF"]
    colors = [palette[i % len(palette)] for i in range(len(lang_df))]

    fig, ax = plt.subplots(figsize=(6.2, 3.8), dpi=150)
    fig.patch.set_facecolor("#131C31")
    ax.set_facecolor("#131C31")

    wedges, texts, autotexts = ax.pie(
        lang_df.values,
        labels=lang_df.index,
        autopct="%1.1f%%",
        startangle=140,
        colors=colors,
        pctdistance=0.78,
        wedgeprops=dict(width=0.42, edgecolor="#131C31", linewidth=2),
        textprops=dict(color="#E2E8F0", fontsize=8.5),
    )
    for autotext in autotexts:
        autotext.set_color("#0B1120")
        autotext.set_fontweight("bold")
        autotext.set_fontsize(7.5)

    ax.set_title("Time by Programming Language", color="#F8FAFC", fontsize=11.5, fontweight="bold", pad=10)
    plt.tight_layout()
    return fig
