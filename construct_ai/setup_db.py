from backend.database.session import SessionLocal, engine, Base
from backend.database.models import User, Organization, RoleEnum
from backend.core.security import get_password_hash

def init_db():
    print("Creating tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Check if admin exists
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        print("Creating admin user...")
        org = Organization(name="Default EPC Org", description="Default organization")
        db.add(org)
        db.commit()
        db.refresh(org)
        
        admin_user = User(
            username="admin",
            email="admin@constructai.com",
            hashed_password=get_password_hash("admin123"),
            role=RoleEnum.ADMIN,
            org_id=org.id
        )
        db.add(admin_user)
        db.commit()
        print("Admin user created successfully (admin / admin123)")
    else:
        print("Admin user already exists.")
        
    db.close()

if __name__ == "__main__":
    init_db()
