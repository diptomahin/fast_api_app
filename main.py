from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, computed_field
from typing import Literal, Optional
from datetime import datetime
import json

app = FastAPI()

DATA_FILE = "data.json"


def load_data():
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


class User(BaseModel):
    name: str = Field(..., description="Name of user")
    roll: int = Field(..., description="Roll number")
    gender: Literal["male", "female"] = Field(..., description="Gender of user")
    b_year: int = Field(..., description="Birth year")

    @computed_field
    @property
    def age(self) -> int:
        current_year = datetime.now().year
        return current_year - self.b_year


class UserUpdate(BaseModel):
    name: Optional[str] = None
    roll: Optional[int] = None
    gender: Optional[Literal["male", "female"]] = None
    b_year: Optional[int] = None


@app.get("/")
def root():
    return {"message": "Hello Welcome To Mahin's First FastApi Project"}


@app.post("/create-user")
def create_user(user: User):
    data = load_data()

    user_id = str(len(data) + 1)

    if user_id in data:
        raise HTTPException(status_code=400, detail="User already exists")

    data[user_id] = user.model_dump()
    save_data(data)

    return {
        "message": "User created successfully",
        "id": user_id,
        "user": data[user_id]
    }


@app.get("/users")
def get_all_users():
    data = load_data()
    return data


@app.put("/edit-user/{user_id}")
def edit_user(user_id: str, user_update: UserUpdate):
    data = load_data()

    if user_id not in data:
        raise HTTPException(status_code=404, detail="User not found")

    existing_user = data[user_id]
    updated_data = {
        **existing_user,
        **user_update.model_dump(exclude_unset=True)
    }

    updated_user = User(**updated_data)

    data[user_id] = updated_user.model_dump()
    save_data(data)

    return {
        "message": "User updated successfully",
        "user": data[user_id]
    }
