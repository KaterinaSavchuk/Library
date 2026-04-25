from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List

app = FastAPI(title="User Management System")

# Тимчасова база даних у пам'яті
users = []

# Модель даних для користувача
class User(BaseModel):
    login: str
    name: str
    email: str

# 1. Головна сторінка з описом маршрутів
@app.get("/", response_class=HTMLResponse)
def home():
    html = """
    <html>
        <head><title>User Manager</title></head>
        <body>
            <h1>Система управління користувачами</h1>
            <p>Доступні маршрути:</p>
            <ul>
                <li><b>GET</b> /user/get-all — отримати всіх користувачів</li>
                <li><b>GET</b> /user/{login} — отримати конкретного користувача</li>
                <li><b>POST</b> /user/add — додати користувача</li>
                <li><b>PUT</b> /user/edit/{login} — змінити дані користувача</li>
                <li><b>DELETE</b> /user/delete/{login} — видалити користувача</li>
            </ul>
        </body>
    </html>
    """
    return HTMLResponse(content=html)

# 2. Отримати всіх користувачів
@app.get("/user/get-all", response_model=List[User])
def get_all_users():
    return users

# 3. Отримати конкретного користувача
@app.get("/user/{login}")
def get_user(login: str):
    for user in users:
        if user["login"] == login:
            return user
    raise HTTPException(status_code=404, detail="Користувача не знайдено")

# 4. Додати нового користувача
@app.post("/user/add")
def add_user(new_user: User):
    # Перевірка, чи не зайнятий логін
    for user in users:
        if user["login"] == new_user.login:
            raise HTTPException(status_code=400, detail="Цей логін уже зайнятий")
    
    user_dict = new_user.model_dump() # Перетворюємо Pydantic модель у dict
    users.append(user_dict)
    return {"message": "Користувача успішно додано", "user": user_dict}

# 5. Редагувати користувача
@app.put("/user/edit/{login}")
def edit_user(login: str, updated_user: User):
    for user in users:
        if user["login"] == login:
            user["name"] = updated_user.name
            user["email"] = updated_user.email
            # Логін зазвичай не змінюють, але можна оновити інші поля
            return {"message": "Дані оновлено", "user": user}
    raise HTTPException(status_code=404, detail="Користувача для редагування не знайдено")

# 6. Видалити користувача
@app.delete("/user/delete/{login}")
def delete_user(login: str):
    for user in users:
        if user["login"] == login:
            users.remove(user)
            return {"message": f"Користувача з логіном '{login}' видалено"}
    raise HTTPException(status_code=404, detail="Користувача не знайдено")