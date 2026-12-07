from backend.core.db.models import Deadline


# Save one deadline for this user
def add_deadline(db, user_id, title, due_date):
    row = Deadline(user_id=user_id, title=title, due_date=due_date)
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "title": row.title, "due_date": row.due_date.isoformat()}