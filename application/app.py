
from flask import Flask, jsonify, Response, request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

# Count total HTTP requests
REQUEST_COUNT = Counter(
    'flask_http_requests_total',
    'Total number of HTTP requests',
    ['method', 'endpoint', 'status']
)

# Measure request processing time
REQUEST_LATENCY = Histogram(
    'flask_http_request_duration_seconds',
    'HTTP request processing time',
    ['endpoint']
)

@app.before_request
def start_timer():
    request.start_time = __import__('time').time()

@app.after_request
def record_metrics(response):
    duration = __import__('time').time() - request.start_time

    REQUEST_COUNT.labels(
        request.method,
        request.endpoint or 'unknown',
        response.status_code
    ).inc()

    REQUEST_LATENCY.labels(
        request.endpoint or 'unknown'
    ).observe(duration)

    return response

@app.route("/")
def home():
    return jsonify(message="Local DevOps Platform is running")

@app.route("/health")
def health():
    return jsonify(status="healthy"), 200

@app.route("/metrics")
def metrics():
    return Response(
        generate_latest(),
        mimetype=CONTENT_TYPE_LATEST
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

