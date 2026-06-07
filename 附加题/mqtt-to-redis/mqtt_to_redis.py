import os
import time
import redis
import paho.mqtt.client as mqtt

MQTT_HOST = os.getenv("MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "edge/sensor/data")

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_KEY = os.getenv("REDIS_KEY", "sensor_data")

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT Broker, code:", rc, flush=True)
    client.subscribe(MQTT_TOPIC, qos=1)
    print("Subscribed topic:", MQTT_TOPIC, flush=True)

def on_message(client, userdata, msg):
    payload = msg.payload.decode("utf-8")
    print("Received:", payload, flush=True)
    r.lpush(REDIS_KEY, payload)
    r.ltrim(REDIS_KEY, 0, 99)

while True:
    try:
        client = mqtt.Client(client_id="cloud-mqtt-to-redis")
        client.on_connect = on_connect
        client.on_message = on_message
        client.connect(MQTT_HOST, MQTT_PORT, 60)
        client.loop_forever()
    except Exception as e:
        print("Error:", e, flush=True)
        time.sleep(5)