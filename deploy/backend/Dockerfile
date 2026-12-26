FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# 依赖层（利用缓存）
COPY deploy/backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# GameQA 后端源码
COPY apps/backend/src /app/src

EXPOSE 8001

CMD ["uvicorn", "src.app.backend.main:app", "--host", "0.0.0.0", "--port", "8001"]