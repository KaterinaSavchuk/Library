from sqlalchemy.orm import Session
from . import models, schemas
from passlib.context import CryptContext

# ✅ Stable on Windows/Python 3.13, no 72-byte limit, no bcrypt backend issues
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


# --------------------
# Authors / Books CRUD
# --------------------
def get_author(db: Session, author_id: int):
    return db.query(models.Author).filter(models.Author.id == author_id).first()


def get_authors(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Author).offset(skip).limit(limit).all()


def create_author(db: Session, author: schemas.AuthorCreate):
    db_author = models.Author(name=author.name)
    db.add(db_author)
    db.commit()
    db.refresh(db_author)
    return db_author


def get_books(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Book).offset(skip).limit(limit).all()


def create_author_book(db: Session, book: schemas.BookCreate, author_id: int):
    # Pydantic v1: book.dict(), v2: book.model_dump()
    payload = book.dict() if hasattr(book, "dict") else book.model_dump()
    db_book = models.Book(**payload, author_id=author_id)
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


# --------------------
# Users / Auth helpers
# --------------------
def get_user(db: Session, login: str):
    return db.query(models.User).filter(models.User.login == login).first()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_user(db: Session, login: str, password: str):
    """Create a user with a hashed password stored in User.password."""
    hashed_password = get_password_hash(password)
    db_user = models.User(login=login, password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, login: str, password: str):
    user = get_user(db, login)
    if not user:
        return None
    if not verify_password(password, user.password):
        return None
    return user