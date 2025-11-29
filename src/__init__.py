import os
import logging
from datetime import datetime

import pymongo
import yaml
import requests
from fastapi import APIRouter, FastAPI
from fastapi.openapi.models import OpenAPI

# PATH SETTINGS
MAIN_PATH = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SYSTEM_DOCS = os.path.join(MAIN_PATH, "system_docs")
CONFIG_DIR = os.path.join(SYSTEM_DOCS, "config")
LOG_DIR = os.path.join(SYSTEM_DOCS, "logs")
for folder in (SYSTEM_DOCS, CONFIG_DIR, LOG_DIR):
    os.makedirs(folder, exist_ok=True)

CONFIG_PATH = os.path.join(CONFIG_DIR, "ctg-oas-v2.yaml")

timestamp = datetime.now().strftime("%Y-%m-%d")
LOG_STRING = f"logs_{timestamp}.log"
LOG_FILE = os.path.join(LOG_DIR, LOG_STRING)

# MONGODB SETTINGS
client = pymongo.MongoClient("localhost", 27017)
db = client["clinical_trials"]
collection = db["clinical_trials"]

# LOGGER SETTINGS
logger = logging.getLogger("clinicaltrials_etl")
logger.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

file_handler = logging.FileHandler(LOG_FILE)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

logger.info("===== ClinicalTrials ETL Log Module started =====")
logger.info(f"LOG_FILE: {LOG_FILE}")
logger.info(f"MAIN_PATH: {MAIN_PATH}")
logger.info(f"CONFIG_PATH: {CONFIG_PATH}")
logger.info(f"LOG_DIR: {LOG_DIR}")

# API SETTINGS
router = APIRouter()

openapi_config = {}
server_url = ""
CT_API_VERSION = None
CT_API_DATA_TIMESTAMP = None

try:
    with open(CONFIG_PATH, "r") as file:
        openapi_config = yaml.safe_load(file) or {}
    logger.info("OpenAPI config loaded successfully from ctg-oas-v2.yaml")
except FileNotFoundError:
    logger.error(f"OpenAPI config file not found at {CONFIG_PATH}")
except Exception as e:
    logger.error(f"Error loading OpenAPI config: {str(e)}")

local_app = FastAPI()

if openapi_config:
    try:
        local_app.openapi = OpenAPI(**openapi_config)
        logger.info("OpenAPI object created successfully from config")
    except Exception as e:
        logger.error(f"Error creating OpenAPI object: {str(e)}")

servers = openapi_config.get("servers", []) if openapi_config else []
if servers:
    server_url = servers[0].get("url", "").rstrip("/")
else:
    server_url = ""

if server_url:
    logger.info(f"ClinicalTrials API base URL: {server_url}")
else:
    logger.warning("No server URL found in OpenAPI config; ClinicalTrials API base URL is empty")

if server_url:
    version_url = f"{server_url}/version"
    try:
        v_resp = requests.get(version_url, timeout=10)
        if v_resp.ok:
            v_json = v_resp.json()
            CT_API_VERSION = v_json.get("apiVersion")
            CT_API_DATA_TIMESTAMP = v_json.get("dataTimestamp")
            logger.info(
                f"CT API /version OK: apiVersion={CT_API_VERSION}, "
                f"dataTimestamp={CT_API_DATA_TIMESTAMP}"
            )
        else:
            logger.error(
                f"CT API /version error: status_code={v_resp.status_code}, "
                f"text={v_resp.text[:200]}"
            )
    except Exception as e:
        logger.error(f"CT API /version request failed: {str(e)}")
else:
    logger.warning("CT API /version health check skipped (no server_url)")

if server_url:
    api_url = f"{server_url}/studies"
    params = {
        "pageSize": 10,
        "pageToken": None,
        "query.cond": "cancer",
        "filter.overallStatus": "RECRUITING",
        "format": "json",
        "countTotal": "true",
    }

    try:
        s_resp = requests.get(api_url, params=params, timeout=20)
        if s_resp.ok:
            s_json = s_resp.json()
            total_count = s_json.get("totalCount")
            studies = s_json.get("studies", [])
            logger.info(
                f"CT API /studies OK: totalCount={total_count}, "
                f"returned={len(studies)} (cancer, RECRUITING)"
            )
        else:
            logger.error(
                f"CT API /studies error: status_code={s_resp.status_code}, "
                f"text={s_resp.text[:200]}"
            )
    except Exception as e:
        logger.error(f"CT API /studies request failed: {str(e)}")
else:
    logger.warning("CT API /studies health check skipped (no server_url)")

logger.info(
    "===== ClinicalTrials ETL diagnose completed. "
    "Logger, MongoDB client and CT API health checks are initialized. ====="
)