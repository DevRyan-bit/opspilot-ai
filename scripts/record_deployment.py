"""Record a deployment in OpsPilot. Used by deploy.sh.

start TAG ENVIRONMENT | success ID | failed ID | rollback ID
"""
import json
import os
import sys
import urllib.request

API = os.environ["OPSPILOT_URL"].rstrip("/") + "/api/v1"
APPLICATION = "OpsPilot"


def call(method: str, path: str, body: dict | None = None, token: str = "") -> dict | list:
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(API + path, data, headers, method=method)
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


def main() -> None:
    action, *args = sys.argv[1:]
    credentials = {"username": os.environ["OPSPILOT_USERNAME"], "password": os.environ["OPSPILOT_PASSWORD"]}
    token = call("POST", "/auth/login", credentials)["access_token"]
    if action == "start":
        tag, environment = args
        apps = [a for a in call("GET", "/applications", token=token) if a["name"] == APPLICATION]
        app = apps[0] if apps else call("POST", "/applications", {"name": APPLICATION}, token)
        body = {"application_id": app["id"], "environment": environment, "image_tag": tag}
        deployment = call("POST", "/deployments", body, token)["id"]
        call("POST", f"/deployments/{deployment}/status?status_value=deploying", token=token)
        print(deployment)
    elif action in ("success", "failed"):
        call("POST", f"/deployments/{args[0]}/status?status_value={action}", token=token)
    elif action == "rollback":
        restored = call("POST", f"/deployments/{args[0]}/rollback", token=token)["id"]
        call("POST", f"/deployments/{restored}/status?status_value=success", token=token)
    else:
        sys.exit(f"unknown action: {action}")


if __name__ == "__main__":
    main()
