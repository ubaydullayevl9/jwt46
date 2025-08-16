from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from config import *
from datetime import datetime, timedelta
from jose import jwt


app = FastAPI(docs_url="/")


"""
schemas
"""

class Token(BaseModel):
    access_token: str
    token_type: str

class User(BaseModel):
    username: str
    hashed_password: str


fake_db = {
    "johndoe":
            {"username": "johndoe",
           "hashed_password": "123"}
}


"""
function
"""

def verify_password(password, hashed_password):
    """

    :param password: Пароль который вводит пользователь в форме аворизации
    :param hashed_password: Пароль который хранится в бд
    :return: Сравнение паролей, True или False
    """
    return password == hashed_password


#Функ для пол user
def get_user(db, username):
    """

    :param db: Закпрос к бд
    :param username: Клуч для получения пользователя
    :return:
    """

    if username in db:
        user_dict = db[username]
        return User(**user_dict)


#Функ для создания токена
def create_access_token(data, expire_date: Optional[timedelta] = None):
    to_encode = data.copy()

    if expire_date:
        expire = datetime.utcnow() + expire_date
    else:
        expire = datetime.utcnow() + timedelta(minutes=10)
    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=algorithm)
    return encoded_jwt

def authenticate_user(db, username, password):
    user = get_user(db, username)
    if user and verify_password(password, user.hashed_password):
        return user
    return False


@app.post("/token", response_model=Token)
async def login(form: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(fake_db, form.username, form.password)
    if not user:
        return HTTPException(status_code=404,
                             detail="Неправильный пароль и имя пользователя")
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token,
            "token_type": "bearer"}


oauth_schema = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth_schema)):
    execption = HTTPException(status_code=404, detail="error")

    try:
        payload = jwt.decode(token, secret_key, algorithms=[algorithm])

        username = payload.get("sub")
        if username in None:
            return execption
    except Exception:
        raise execption
    user = get_user(fake_db, username)
    if user:
        return user
    return execption

@app.get("/user/me", response_model=User)
async def user_me(user: User = Depends(get_current_user)):
    return user

