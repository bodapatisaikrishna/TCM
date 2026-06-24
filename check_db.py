from application.orm import database
from application.orm.crud import auth_user
from sqlalchemy.orm import Session

# Init DB
database.Base.metadata.create_all(bind=database.engine)
db = database.SessionLocal()

try:
    print("Database connection successful.")
    user = auth_user.get_user(db, "guest@example.com")
    if user:
        print(f"User found: {user.email}")
    else:
        print("User not found, registering...")
        user = auth_user.register_user(db, "guest@example.com", "guestpassword")
        print(f"User registered: {user.email}")
except Exception as e:
    print(f"Database Error: {e}")
finally:
    db.close()
