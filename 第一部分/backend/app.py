from flask import Flask, request, jsonify
import logging

app = Flask(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

@app.route("/")
def index():
    app.logger.info("收到请求：%s %s 来自 %s", request.method, request.path, request.remote_addr)
    return "Backend is running"

@app.route("/api/hello")
def hello():
    app.logger.info("收到请求：%s %s 来自 %s", request.method, request.path, request.remote_addr)
    return "Hello from the backend!"
    
@app.route('/api/ping', methods=['GET'])
def ping():
    return jsonify({"status": "ok"})

# 添加 Redis 相关接口（用于任务4可选，方便测试）
@app.route('/api/redis/set', methods=['POST'])
def redis_set():
    """写入 Redis 数据（可选，用于测试）"""
    try:
        import redis
        import os
        
        redis_host = os.getenv('REDIS_HOST', 'redis-svc')
        redis_port = int(os.getenv('REDIS_PORT', 6379))
        redis_password = os.getenv('REDIS_PASSWORD', '')
        
        if redis_password:
            r = redis.Redis(host=redis_host, port=redis_port, password=redis_password, decode_responses=True)
        else:
            r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
        
        data = request.get_json()
        key = data.get('key')
        value = data.get('value')
        
        if not key or not value:
            return jsonify({"error": "key and value are required"}), 400
        
        r.set(key, value)
        return jsonify({"status": "success", "key": key, "value": value})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/redis/get/<key>', methods=['GET'])
def redis_get(key):
    """读取 Redis 数据（可选，用于测试）"""
    try:
        import redis
        import os
        
        redis_host = os.getenv('REDIS_HOST', 'redis-svc')
        redis_port = int(os.getenv('REDIS_PORT', 6379))
        redis_password = os.getenv('REDIS_PASSWORD', '')
        
        if redis_password:
            r = redis.Redis(host=redis_host, port=redis_port, password=redis_password, decode_responses=True)
        else:
            r = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)
        
        value = r.get(key)
        return jsonify({"key": key, "value": value})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)