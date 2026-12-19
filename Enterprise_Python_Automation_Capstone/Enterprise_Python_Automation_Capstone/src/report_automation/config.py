import os
from pathlib import Path

API_URL = os.getenv(
    "REPORT_API_URL",
    "https://jsonplaceholder.typicode.com/posts"
)
OUTPUT_DIR = Path(os.getenv("REPORT_OUTPUT_DIR", "reports"))
REQUEST_TIMEOUT = int(os.getenv("REPORT_REQUEST_TIMEOUT", "20"))
