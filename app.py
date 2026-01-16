#!/usr/bin/python

import logging
import os
import time

from flask import Flask, request

app = Flask(__name__)

# Log to stdout (Docker/K8s friendly). Override with LOG_LEVEL=DEBUG|INFO|WARNING|ERROR.
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("hello-world-python")

START = time.time()


def elapsed():
    running = time.time() - START
    minutes, seconds = divmod(running, 60)
    hours, minutes = divmod(minutes, 60)
    return "%d:%02d:%02d" % (hours, minutes, seconds)


@app.route("/")
def root():
    logger.info(
        "request",
        extra={
            "method": request.method,
            "path": request.path,
            "remote_addr": request.headers.get("X-Forwarded-For", request.remote_addr),
            "user_agent": request.headers.get("User-Agent"),
            "uptime": elapsed(),
        },
    )
    return "Hello World (Python)! (up %s)\n" % elapsed()


if __name__ == "__main__":
    logger.info("starting server", extra={"host": "0.0.0.0", "port": 8080})
    app.run(debug=True, host="0.0.0.0", port=8080)
