FROM python:3.11-slim

WORKDIR /app
COPY src/Docker/requirements.txt .
COPY src/FastApi/servicio/ servicio/
RUN pip install -r requirements.txt

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
