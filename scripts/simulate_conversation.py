from core.handler import handle_user_message
from app.db.session import SessionLocal
from app.db.addUser import get_or_create_user
from datetime import datetime
import uuid

def run():
    db = SessionLocal()

    # Public identifier (phone number)
    external_id = "919855720694"

    # Create or fetch user
    user = get_or_create_user(db, external_id=external_id)
    user_id = user.id  # UUID 

    session_id = f"{user_id}_S1"

    working_memory = None
    semantic_memory = None
    previous_user_message = None
    last_message_time = None
    message_count = 0
    last_intensity = 0.0

    print("Kairo local simulation started. Type 'exit' to stop.\n")

    while True:
        user_message = input("You: ")
        if user_message.lower() == "exit":
            break

        result = handle_user_message(
            db=db,
            user_id=user_id,               # UUID 
            session_id=session_id,
            user_message=user_message,
            working_memory=working_memory,
            semantic_memory=semantic_memory,
            previous_user_message=previous_user_message,
            last_message_time=last_message_time,
            message_count=message_count,
            last_intensity=last_intensity,
        )

        print("\nKairo:", result["response"], "\n")

        previous_user_message = result["previous_user_message"]
        last_message_time = result["last_message_time"]
        message_count = result["message_count"]
        last_intensity = result["last_intensity"]


if __name__ == "__main__":
    run()
