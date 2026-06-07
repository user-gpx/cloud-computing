FROM swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mqtt_to_redis.py .

CMD ["python", "mqtt_to_redis.py"]