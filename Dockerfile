FROM python:3.14-slim

WORKDIR /app

RUN pip install --no-cache-dir \
    fastapi==0.162.2 \
    uvicorn==0.54.0 \
    SQLAlchemy==2.1.8 \
    pydantic==2.14.3 \
    "pwdlib[argon2]==0.3.1" \
    python-dotenv==1.2.4 \
    python-multipart==0.0.33 \
    itsdangerous==2.2.0 \
    Jinja2==3.1.6 \
    "psycopg[binary]>=3.2,<4"

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]