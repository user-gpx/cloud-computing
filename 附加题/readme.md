# 云边协同实验 README

## 项目概述

本实验模拟 **边缘传感器 → 云端 K8s + Redis** 的数据流：

* **本地边缘节点**：运行 `sensor_publisher.py`，周期性生成温湿度数据并通过 MQTT 发布到云端 Broker。
* **云端 K8s 集群**：

  * **Mosquitto Pod**：MQTT Broker，接收来自边缘节点的消息。
  * **mqtt-to-redis Pod**：订阅 MQTT 消息并写入 Redis。
  * **Redis Pod**：存储传感器数据，用于查询和后续分析。

---

## 本地环境准备

1. WSL2
2. Python 3.x
3. Docker
4. kubectl（用于管理云端 K8s）
5. 华为 SWR 账号与命名空间，例如 `cloud-computing`

---

## 本地构建与上传 SWR
这是因为云端拉取官方镜像失败

### 1. 拉取基础镜像（Python / Mosquitto）

```bash
# 拉取 Python
docker pull python:3.10-slim
docker tag python:3.10-slim swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/python:3.10-slim
docker push swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/python:3.10-slim

# 拉取 Mosquitto 官方镜像
docker pull eclipse-mosquitto:2
docker tag eclipse-mosquitto:2 swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/mosquitto:v1
docker push swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/mosquitto:v1
```

> 注意：镜像都推到你自己命名空间下，确保云端 K8s 可拉取。

---

### 2. 构建 mqtt-to-redis 镜像

在 `mqtt-to-redis` 目录下：

```bash
docker build --provenance=false -t swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/mqtt-to-redis:v1 .
docker push swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/mqtt-to-redis:v1
```

Dockerfile 示例（使用 SWR 上的 Python 基础镜像）：

```dockerfile
FROM swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mqtt_to_redis.py .

CMD ["python", "mqtt_to_redis.py"]
```

---

## 云端 K8s 部署

### 1. 创建命名空间

```bash
kubectl create namespace edge-cloud
kubectl config set-context --current --namespace=edge-cloud
```

### 2. 部署 Redis

`redis.yaml` 示例：

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: redis
spec:
  replicas: 1
  selector:
    matchLabels:
      app: redis
  template:
    metadata:
      labels:
        app: redis
    spec:
      containers:
        - name: redis
          image: swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/redis:7-alpine
          imagePullPolicy: IfNotPresent
          ports:
            - containerPort: 6379
---
apiVersion: v1
kind: Service
metadata:
  name: redis
spec:
  type: ClusterIP
  selector:
    app: redis
  ports:
    - port: 6379
      targetPort: 6379
```

部署：

```bash
kubectl apply -f redis.yaml
kubectl get pods
kubectl get svc redis
```

---

### 3. 部署 Mosquitto

`mosquitto.yaml` 示例：

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: mosquitto-config
data:
  mosquitto.conf: |
    listener 1883
    allow_anonymous true
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mosquitto
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mosquitto
  template:
    metadata:
      labels:
        app: mosquitto
    spec:
      containers:
        - name: mosquitto
          image: swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/mosquitto:v1
          imagePullPolicy: Always
          ports:
            - containerPort: 1883
          volumeMounts:
            - name: mosquitto-config
              mountPath: /mosquitto/config/mosquitto.conf
              subPath: mosquitto.conf
      volumes:
        - name: mosquitto-config
          configMap:
            name: mosquitto-config
---
apiVersion: v1
kind: Service
metadata:
  name: mosquitto
spec:
  type: NodePort
  selector:
    app: mosquitto
  ports:
    - name: mqtt
      port: 1883
      targetPort: 1883
      nodePort: 31883
```

部署：

```bash
kubectl apply -f mosquitto.yaml
kubectl get pods
kubectl get svc mosquitto
```

---

### 4. 部署 mqtt-to-redis

`mqtt-to-redis.yaml` 示例：

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mqtt-to-redis
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mqtt-to-redis
  template:
    metadata:
      labels:
        app: mqtt-to-redis
    spec:
      containers:
        - name: mqtt-to-redis
          image: swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/mqtt-to-redis:v1
          imagePullPolicy: Always
          env:
            - name: MQTT_HOST
              value: "mosquitto"
            - name: MQTT_PORT
              value: "1883"
            - name: MQTT_TOPIC
              value: "edge/sensor/data"
            - name: REDIS_HOST
              value: "redis"
            - name: REDIS_PORT
              value: "6379"
            - name: REDIS_KEY
              value: "sensor_data"
```

部署：

```bash
kubectl apply -f mqtt-to-redis.yaml
kubectl get pods
kubectl logs -f deployment/mqtt-to-redis
```

---

## 本地边缘节点模拟

创建 `sensor_publisher.py`：

```python
import json, random, time
from datetime import datetime
import paho.mqtt.client as mqtt

MQTT_HOST = "<云端公网IP>"
MQTT_PORT = 31883
MQTT_TOPIC = "edge/sensor/data"
DEVICE_ID = "edge-device-001"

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
```

运行：

```bash
python sensor_publisher.py
```

---

## 验证

1. **mqtt-to-redis 日志**：

```bash
kubectl logs -f deployment/mqtt-to-redis
```

应显示：

```text
Received: {"device_id":"edge-device-001","temperature":24.5,"humidity":60.3,...}
```

2. **Redis 数据**：

```bash
kubectl exec -it deployment/redis -- redis-cli
LLEN sensor_data
LRANGE sensor_data 0 5
```

---

## 完整数据流

```
本地 Python 脚本
      │
      ▼
云端 Mosquitto Pod (Broker)
      │
      ▼
mqtt-to-redis Pod (订阅服务)
      │
      ▼
Redis Pod (存储传感器数据)
```

---

## 截图建议

* Mosquitto / Redis / mqtt-to-redis Pod 状态
* NodePort / ClusterIP 服务状态
* sensor_publisher 发布日志
* mqtt-to-redis 接收日志
* Redis 查询数据
* 项目目录结构图或架构图

---

这个 README 直接覆盖了：

* 本地构建镜像
* SWR 上传
* 云端部署
* 本地发送数据
* 云端验证

适合直接提交或放报告里。
