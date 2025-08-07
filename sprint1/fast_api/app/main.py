from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .database import Database
from .models import PerevalAdded, PerevalResponse, StatusEnum
from .schemas import PerevalCreate
from datetime import datetime
import json

app = FastAPI()

# Настройки CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/submitData/", response_model=PerevalResponse)
async def submit_data(pereval: PerevalAdded):
    try:
        with Database() as db:
            # Проверяем существование пользователя
            user_query = """
                SELECT id FROM users WHERE email = %s
            """
            user_data = db.fetch_one(user_query, (pereval.user.email,))

            if not user_data:
                # Создаем нового пользователя
                user_query = """
                    INSERT INTO users (email, fam, name, otc, phone)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id
                """
                user_data = db.fetch_one(
                    user_query,
                    (
                        pereval.user.email,
                        pereval.user.fam,
                        pereval.user.name,
                        pereval.user.otc,
                        pereval.user.phone,
                    ),
                )
            user_id = user_data[0]

            # Добавляем координаты
            coords_query = """
                INSERT INTO coords (latitude, longitude, height)
                VALUES (%s, %s, %s)
                RETURNING id
            """
            coords_data = db.fetch_one(
                coords_query,
                (
                    pereval.coords.latitude,
                    pereval.coords.longitude,
                    pereval.coords.height,
                ),
            )
            coords_id = coords_data[0]

            # Добавляем перевал
            pereval_query = """
                INSERT INTO pereval_added (
                    user_id, coords_id, beauty_title, title,
                    other_titles, connect, add_time, status,
                    winter_level, summer_level, autumn_level, spring_level
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """
            pereval_data = db.fetch_one(
                pereval_query,
                (
                    user_id,
                    coords_id,
                    pereval.beauty_title,
                    pereval.title,
                    pereval.other_titles,
                    pereval.connect,
                    datetime.now(),
                    StatusEnum.new.value,
                    pereval.level.winter,
                    pereval.level.summer,
                    pereval.level.autumn,
                    pereval.level.spring,
                ),
            )
            pereval_id = pereval_data[0]

            # Добавляем изображения
            for image in pereval.images:
                image_query = """
                    INSERT INTO pereval_images (pereval_id, image, title)
                    VALUES (%s, %s, %s)
                """
                db.execute(
                    image_query,
                    (pereval_id, image.data, image.title),
                )

            return PerevalResponse(
                status=200,
                message="Запрос успешно обработан",
                id=pereval_id,
            )

    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)