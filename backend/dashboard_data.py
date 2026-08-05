# dashboard_data.py
# Prepares structured data for athlete intelligence dashboards
# Different roles see different data

from typing import Dict, List
from datetime import datetime

def generate_athlete_dashboard(
    athlete_username: str,
    risk_history: List[Dict],
    athlete_profile: Dict,
    latest_recommendations: Dict
) -> Dict:
    """
    Generates complete athlete dashboard data.

    Why this function:
    The athlete needs to see their risk trend over time,
    not just the latest result. This function prepares
    all historical and current data in one structured response.
    """

    # Calculate trend — is athlete getting better or worse?
    trend = "stable"
    if len(risk_history) >= 2:
        latest_score = risk_history[-1].get("overall_risk_score", 0)
        previous_score = risk_history[-2].get("overall_risk_score", 0)

        if latest_score < previous_score - 5:
            trend = "improving"
        elif latest_score > previous_score + 5:
            trend = "worsening"
        else:
            trend = "stable"

    # Calculate average risk score across all sessions
    avg_risk = 0
    if risk_history:
        scores = [r.get("overall_risk_score", 0) for r in risk_history]
        avg_risk = round(sum(scores) / len(scores), 2)

    # Find highest risk session
    highest_risk_session = None
    if risk_history:
        highest_risk_session = max(
            risk_history,
            key=lambda x: x.get("overall_risk_score", 0)
        )

    return {
        "athlete_info": {
            "username": athlete_username,
            "sport_type": athlete_profile.get("sport_type", "Not specified"),
            "position": athlete_profile.get("position", "Not specified"),
            "age": athlete_profile.get("age", "Not specified"),
            "training_load": athlete_profile.get("training_load", "moderate")
        },
        "risk_summary": {
            "latest_risk_score": risk_history[-1].get("overall_risk_score", 0) if risk_history else 0,
            "latest_risk_level": risk_history[-1].get("risk_level", "Unknown") if risk_history else "No data",
            "average_risk_score": avg_risk,
            "trend": trend,
            "total_sessions_analyzed": len(risk_history),
            "highest_risk_session": highest_risk_session
        },
        "risk_history": risk_history,
        "latest_recommendations": latest_recommendations,
        "alerts": generate_alerts(risk_history)
    }


def generate_alerts(risk_history: List[Dict]) -> List[Dict]:
    """
    Generates alerts based on risk history.

    Why this function:
    The notification system needs to know when to alert
    the athlete or coach about concerning risk patterns.
    """
    alerts = []

    if not risk_history:
        return alerts

    latest = risk_history[-1] if risk_history else {}
    latest_score = latest.get("overall_risk_score", 0)
    latest_level = latest.get("risk_level", "LOW")

    # Alert 1 — Current high risk
    if latest_level == "HIGH":
        alerts.append({
            "type": "danger",
            "title": "High Injury Risk Detected",
            "message": f"Latest session shows HIGH risk score of {latest_score}. Immediate attention required.",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
        })

    # Alert 2 — Worsening trend
    if len(risk_history) >= 3:
        recent_scores = [r.get("overall_risk_score", 0) for r in risk_history[-3:]]
        if all(recent_scores[i] < recent_scores[i+1] for i in range(len(recent_scores)-1)):
            alerts.append({
                "type": "warning",
                "title": "Risk Score Increasing",
                "message": "Risk score has been increasing over last 3 sessions. Review training load.",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
            })

    # Alert 3 — Good progress
    if len(risk_history) >= 2:
        if risk_history[-1].get("overall_risk_score", 0) < risk_history[-2].get("overall_risk_score", 0) - 10:
            alerts.append({
                "type": "success",
                "title": "Risk Score Improving",
                "message": "Great progress — risk score has improved significantly since last session.",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
            })

    return alerts


def generate_coach_dashboard(
    team_athletes: List[str],
    athlete_risk_data: List[Dict]
) -> Dict:
    """
    Generates team overview for coach dashboard.

    Why this function:
    Coaches need to see ALL athletes at once and quickly
    identify who needs attention. This summarizes the entire team.
    """

    high_risk_athletes = []
    medium_risk_athletes = []
    low_risk_athletes = []

    for athlete_data in athlete_risk_data:
        risk_level = athlete_data.get("risk_level", "LOW")
        if risk_level == "HIGH":
            high_risk_athletes.append(athlete_data)
        elif risk_level == "MEDIUM":
            medium_risk_athletes.append(athlete_data)
        else:
            low_risk_athletes.append(athlete_data)

    return {
        "team_summary": {
            "total_athletes": len(team_athletes),
            "high_risk_count": len(high_risk_athletes),
            "medium_risk_count": len(medium_risk_athletes),
            "low_risk_count": len(low_risk_athletes)
        },
        "high_risk_athletes": high_risk_athletes,
        "medium_risk_athletes": medium_risk_athletes,
        "low_risk_athletes": low_risk_athletes,
        "team_alert": "URGENT — Multiple athletes at high risk" if len(high_risk_athletes) > 2 else "Team risk levels acceptable"
    }