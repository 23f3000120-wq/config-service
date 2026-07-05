import os
import yaml
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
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
# YAML layer
# -----------------------
if os.path.exists("config.development.yaml"):
    with open("config.development.yaml") as f:
        data = yaml.safe_load(f) or {}
        config.update(data)

# -----------------------
# .env layer
# -----------------------
load_dotenv()

mapping = {
    "NUM_WORKERS": "workers",
    "APP_DEBUG": "debug",
    "APP_LOG_LEVEL": "log_level",
    "APP_API_KEY": "api_key",
}

for env_key, cfg_key in mapping.items():
    value = os.getenv(env_key)
    if value is not None:
        config[cfg_key] = value

# -----------------------
# OS environment layer
# -----------------------
mapping = {
    "APP_PORT": "port",
    "APP_WORKERS": "workers",
    "APP_DEBUG": "debug",
    "APP_LOG_LEVEL": "log_level",
    "APP_API_KEY": "api_key",
}

for env_key, cfg_key in mapping.items():
    value = os.environ.get(env_key)
    if value is not None:
        config[cfg_key] = value


def to_bool(value):
    return str(value).lower() in ("true", "1", "yes", "on")


def convert(key, value):
    if key in ("port", "workers"):
        return int(value)
    if key == "debug":
        return to_bool(value)
    return str(value)


@app.get("/")
def root():
    return {"message": "Config service running"}


@app.get("/effective-config")
def effective_config(request: Request):
    result = config.copy()

    # CLI overrides
    for item in request.query_params.getlist("set"):
        if "=" in item:
            key, value = item.split("=", 1)
            result[key] = value

    # Type conversion
    for key in list(result.keys()):
        result[key] = convert(key, result[key])

    # Mask secret
    result["api_key"] = "****"

    return result
