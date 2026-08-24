from sqlalchemy import create_engine, text
from src.config import DATABASE_URL

engine = create_engine(DATABASE_URL)


def authenticate_user(username, password):
    query = text("""
        SELECT id, username, email
        FROM users
        WHERE username = :u AND password_hash = :p
    """)
    with engine.connect() as conn:
        result = conn.execute(query, {"u": username, "p": password}).fetchone()
    return result