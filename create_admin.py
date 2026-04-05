from database import SessionLocal, engine
from model import Base, User

Base.metadata.create_all(bind=engine)
db = SessionLocal()

admin = User(
    name="Admin",
    email="admin@finance.com",
    password="admin123",
    role="admin",
    status="active"
)

db.add(admin)
db.commit()
db.refresh(admin)
print("Admin created successfully! ID:", admin.id)