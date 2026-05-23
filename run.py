import subprocess
import sys
import time
import requests


def wait_for_service(url, retries=20):
    for _ in range(retries):
        try:
            response = requests.get(url, timeout=2)
            if response.status_code < 500:
                return True
        except Exception:
            pass

        time.sleep(1)

    return False


def main():
    print("Starting mock order API...")

    order_api = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "order_api:app",
            "--port",
            "8080"
        ]
    )

    if not wait_for_service("http://127.0.0.1:8080/healthz"):
        print("Order API failed to start.")
        order_api.terminate()
        return

    print("Order API started.")

    print("Starting support agent...")

    agent_api = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--port",
            "8000"
        ]
    )

    if not wait_for_service("http://127.0.0.1:8000"):
        print("Support agent failed to start.")
        order_api.terminate()
        agent_api.terminate()
        return

    print("Support agent started.")
    print("Swagger UI: http://127.0.0.1:8000/docs")
    print("Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("Stopping services...")
        order_api.terminate()
        agent_api.terminate()


if __name__ == "__main__":
    main()