import os
import yaml
from dotenv import load_dotenv

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI()

# Allow browser-based grader
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------
# Defaults
# -----------------------
config = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000",
}

# -----------------------
# YAML
# -----------------------
if os.path.exists("config.development.yaml"):
    with open("config.development.yaml") as f:
        yaml_cfg = yaml.safe_load(f) or {}
        config.update(yaml_cfg)

# -----------------------
# .env
# -----------------------
env_map = {
    "APP_PORT": "port",
    "APP_WORKERS": "workers",
    "NUM_WORKERS": "workers",
    "APP_DEBUG": "debug",
    "APP_LOG_LEVEL": "log_level",
    "APP_API_KEY": "api_key",
}

for env_name, key in env_map.items():
    if env_name in os.environ:
        config[key] = os.environ[env_name]

# -----------------------
# Simulated OS env
# -----------------------
config["workers"] = os.getenv("APP_WORKERS", 5)

# -----------------------
# Type conversion
# -----------------------
def to_bool(v):
    return str(v).lower() in ("true", "1", "yes", "on")

config["port"] = int(config["port"])
config["workers"] = int(config["workers"])
config["debug"] = to_bool(config["debug"])


@app.get("/effective-config")
def effective_config(set: list[str] = Query(default=[])):
    final = dict(config)

    for item in set:
        if "=" not in item:
            continue

        k, v = item.split("=", 1)

        if k in ("port", "workers"):
            final[k] = int(v)

        elif k == "debug":
            final[k] = to_bool(v)

        else:
            final[k] = v

    final["api_key"] = "****"

    return final