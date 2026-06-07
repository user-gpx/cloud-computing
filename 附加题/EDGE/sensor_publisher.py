import json
import random
import time
from datetime import datetime
import os
import paho.mqtt.client as mqtt

# 云端 Mosquitto 信息，从环境变量读取
MQTT_HOST = os.getenv("MQTT_HOST", "116.63.178.141")  # 默认值可写云端公网IP
MQTT_PORT = int(os.getenv("MQTT_PORT", "31883"))      # NodePort
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "edge/sensor/data")

DEVICE_ID = os.getenv("DEVICE_ID", "edge-device-001")

client = mqtt.Client(client_id=DEVICE_ID)
client.connect(MQTT_HOST, MQTT_PORT, 60)
client.loop_start()

while True:
    payload = {
        "device_id": DEVICE_ID,
        "temperature": round(random.uniform(20, 35), 2),
        "humidity": round(random.uniform(40, 80), 2),
        "timestamp": datetime.now().isoformat()
    }
    client.publish(MQTT_TOPIC, json.dumps(payload), qos=1)
    print("Published:", payload)
    time.sleep(1)