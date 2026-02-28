from sqlalchemy import select

from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models.models import User, UserRole


def run():
    db = SessionLocal()
    try:
        if not db.scalar(select(User).where(User.email == 'dm@local.dev')):
            db.add(User(name='Admin DM', email='dm@local.dev', password_hash=get_password_hash('123456'), role=UserRole.DM))
        if not db.scalar(select(User).where(User.email == 'plrj@local.dev')):
            db.add(User(name='Solicitante PLRJ', email='plrj@local.dev', password_hash=get_password_hash('123456'), role=UserRole.PLRJ))
        db.commit()
    finally:
        db.close()


if __name__ == '__main__':
    run()
