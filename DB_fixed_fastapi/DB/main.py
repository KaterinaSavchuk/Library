from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
import secrets

from . import crud, models, schemas
from .database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)
app = FastAPI()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
TOKENS: dict[str, str] = {}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# users
@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = crud.get_user(db, user.login)
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")
    return crud.create_user(db, login=user.login, password=user.password)

#author
@app.post("/authors/", response_model=schemas.Author)
def create_author(author: schemas.AuthorCreate, db: Session = Depends(get_db)):
    return crud.create_author(db=db, author=author)

@app.get("/authors/", response_model=list[schemas.Author])
def read_authors(skip: int=0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_authors(db, skip=skip, limit=limit)

@app.get("/authors/{author_id}", response_model=schemas.Author)
def read_author(author_id: int, db: Session = Depends(get_db)):
    db_author = crud.get_author(db, author_id=author_id)
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    return db_author
#book
@app.get("/books/", response_model=list[schemas.Book])
def read_books(skip: int=0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_books(db, skip=skip, limit=limit)

@app.post("/authors/{author_id}/books", response_model=schemas.Book)
def create_book_for_author(author_id:int, book: schemas.BookCreate, db: Session = Depends(get_db)):
    return crud.create_author_book(db=db, book=book, author_id=author_id)

@app.post("/token")
def token_get(form_data: Annotated[OAuth2PasswordRequestForm,Depends()], db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect login or password")
    token = secrets.token_urlsafe(32)
    TOKENS[token] = getattr(user, "login", getattr(user, "username", form_data.username))
    return {"access_token": token, "token_type": "bearer"}

@app.get("/protected")
def protected(token: Annotated[str, Depends(oauth2_scheme)]):
    login = TOKENS.get(token)
    if not login:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    return {"msg": f"{login}, welcome to the admin panel!"}