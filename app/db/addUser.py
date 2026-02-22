from app.db.models import User
from sqlalchemy.orm import Session


def get_or_create_user(db: Session, external_id: str) -> User:
    user = (
        db.query(User)
        .filter(User.external_id == external_id)
        .first()
    )

    if user:
        return user

    user = User(external_id=external_id)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
