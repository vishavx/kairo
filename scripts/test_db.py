from app.db.session import SessionLocal
from app.db.models import User

db = SessionLocal()

user = User(external_id="test_user_001")
db.add(user)
db.commit()

print("User inserted:", user.id)

db.close()
