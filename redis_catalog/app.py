import os, json
from functools import wraps
from flask import Flask, jsonify
from redis import Redis
from redis.exceptions import RedisError
import mysql.connector

app = Flask(__name__)
cache = Redis.from_url(os.getenv('REDIS_URL', 'redis://localhost:6379/0'), decode_responses=True, socket_timeout=2, socket_connect_timeout=2)
KEY = 'catalog:products:v1'

def cached(key, ttl=300):
    def decorator(fn):
        @wraps(fn)
        def wrapper():
            try:
                value = cache.get(key)
                if value is not None:
                    return json.loads(value), 'HIT'
            except RedisError:
                app.logger.warning('Redis unavailable; using database')
            data = fn()
            try:
                cache.setex(key, ttl, json.dumps(data))
            except RedisError:
                return data, 'BYPASS'
            return data, 'MISS'
        return wrapper
    return decorator

@cached(KEY, ttl=300)
def get_catalog():
    conn = mysql.connector.connect(host=os.getenv('DB_HOST','localhost'), port=int(os.getenv('DB_PORT','3306')), user=os.getenv('DB_USER','catalog'), password=os.getenv('DB_PASSWORD','catalog_dev'), database=os.getenv('DB_NAME','catalog'))
    try:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute('SELECT id, name, category, price FROM products ORDER BY id')
            return [{**row, 'price': str(row['price'])} for row in cursor.fetchall()]
        finally:
            cursor.close()
    finally:
        conn.close()

@app.get('/')
def home():
    return jsonify(endpoints=['GET /products','POST /cache/invalidate'])

@app.get('/products')
def products():
    try:
        data, status = get_catalog()
    except mysql.connector.Error:
        app.logger.exception('Database error')
        return jsonify(error='Database unavailable'), 503
    response = jsonify(data)
    response.headers['X-Cache'] = status
    return response

@app.post('/cache/invalidate')
def invalidate():
    try:
        return jsonify(deleted=cache.delete(KEY))
    except RedisError:
        return jsonify(error='Redis unavailable'), 503

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
