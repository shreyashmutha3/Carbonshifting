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
        org = db.query(Organization).filter(Organization.name == "Default EPC Org").first()
        if not org:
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
        print("Admin user created successfully (admin / admin123)")
    else:
        print("Admin user already exists.")
        
    # Check if shreyash mutha exists
    shreyash = db.query(User).filter(User.username == "shreyash mutha").first()
    if not shreyash:
        print("Creating user 'shreyash mutha'...")
        org = db.query(Organization).first()
        if not org:
            org = Organization(name="Default EPC Org", description="Default organization")
            db.add(org)
            db.commit()
            db.refresh(org)
            
        shreyash_user = User(
            username="shreyash mutha",
            email="shreyash@constructai.com",
            hashed_password=get_password_hash("password123"),
            role=RoleEnum.ADMIN,
            org_id=org.id
        )
        db.add(shreyash_user)
        db.commit()
        print("User 'shreyash mutha' created successfully (shreyash mutha / password123)")
    else:
        print("User 'shreyash mutha' already exists.")
        
    db.close()

if __name__ == "__main__":
    init_db()
