FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY entrypoint.sh .
RUN chmod +x entrypoint.sh

# 设置环境变量
ENV FLASK_APP=app:create_app
ENV FLASK_RUN_PORT=5000

ENTRYPOINT ["./entrypoint.sh"]

