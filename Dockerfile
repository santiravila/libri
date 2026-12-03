FROM python:3.12-slim

WORKDIR /code

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY ./app /code/app
COPY ./frontend /code/frontend
COPY ./alembic /code/alembic
COPY ./alembic.ini /code/alembic.ini

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]