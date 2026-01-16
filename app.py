#!/usr/bin/python

import json
import logging
import os
import time
import uuid

from flask import Flask, g, request

app = Flask(__name__)

START = time.time()


def elapsed() -> str:
    running = time.time() - START
    minutes, seconds = divmod(running, 60)
    hours, minutes = divmod(minutes, 60)
    return "%d:%02d:%02d" % (hours, minutes, seconds)


class JsonFormatter(logging.Formatter):
    """Minimal JSON formatter for structured logs."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": self.formatTime(record, datefmt="%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }

        for key in (
            "request_id",
            "method",
            "path",
            "remote_addr",
            "user_agent",
            "status",
            "duration_ms",
            "host",
            "port",
        ):
            if hasattr(record, key):
                payload[key] = getattr(record, key)

        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)

        return json.dumps(payload, separators=(",", ":"), sort_keys=True)


def setup_logging() -> logging.Logger:
    # Log to stdout (Docker/K8s friendly). Override with LOG_LEVEL=DEBUG|INFO|WARNING|ERROR.
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, log_level, logging.INFO)

    handler = logging.StreamHandler()
    handler.setLevel(level)
    handler.setFormatter(JsonFormatter())

    root = logging.getLogger()
    root.setLevel(level)
    # Avoid duplicate handlers if reloaded (e.g., Flask debug reloader)
    root.handlers = [handler]

    return logging.getLogger("hello-world-python")


logger = setup_logging()


@app.before_request
def add_request_context():
    g.start_time = time.time()
    g.request_id = request.headers.get("X-Request-Id") or str(uuid.uuid4())


@app.after_request
def log_request(response):
    duration_ms = int((time.time() - getattr(g, "start_time", time.time())) * 1000)
    logger.info(
        "request",
        extra={
            "request_id": getattr(g, "request_id", None),
            "method": request.method,
            "path": request.path,
            "remote_addr": request.headers.get("X-Forwarded-For", request.remote_addr),
            "user_agent": request.headers.get("User-Agent"),
            "status": response.status_code,
            "duration_ms": duration_ms,
        },
    )
    response.headers["X-Request-Id"] = getattr(g, "request_id", "")
    return response


@app.route("/")
def root():
    return "Hello World (Python)! (up %s)\n" % elapsed()


if __name__ == "__main__":
    logger.info("starting server", extra={"host": "0.0.0.0", "port": 8080})
    app.run(debug=True, host="0.0.0.0", port=8080)
