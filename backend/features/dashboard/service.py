from datetime import datetime, timedelta, timezone

from backend.core.db.models import QuizAttempt, TopicMastery


# The score (0 to 1) of every topic of this user, sorted by topic name
def get_mastery(db, user_id):
    rows = (db.query(TopicMastery)
            .filter(TopicMastery.user_id == user_id)
            .order_by(TopicMastery.topic)
            .all())
    return [{"topic": r.topic, "score": round(r.score, 2)} for r in rows]


# Count the days in a row (ending today or yesterday) with at least one answer
def get_streak(db, user_id):
    rows = db.query(QuizAttempt.created_at).filter(QuizAttempt.user_id == user_id).all()
    days = {row[0].date() for row in rows}

    day = datetime.now(timezone.utc).date()
    if day not in days:
        day = day - timedelta(days=1)

    streak = 0
    while day in days:
        streak += 1
        day = day - timedelta(days=1)
    return streak