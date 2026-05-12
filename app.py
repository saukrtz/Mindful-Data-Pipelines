import pandas as pd
import os
import logging
import re
import json
from typing import Optional, Dict

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Reference Schema (for Drift Detection)
REFERENCE_SCHEMA = {
    "customer_id": "int64",
    "revenue": "float64",
    "email": "object"
}

def validate_email(email: str) -> bool:
    """Regex based email validation."""
    if not isinstance(email, str):
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def check_schema_drift(df: pd.DataFrame, file_name: str):
    """Detects if incoming schema differs from reference schema."""
    current_schema = df.dtypes.to_dict()
    drifts = []
    
    for col, dtype in REFERENCE_SCHEMA.items():
        if col not in current_schema:
            drifts.append(f"Missing column: {col}")
        elif str(current_schema[col]) != dtype:
            # Handle special cases like int being loaded as float due to nulls
            if not (dtype == "float64" and str(current_schema[col]) == "int64"):
                drifts.append(f"Type mismatch for {col}: Expected {dtype}, Got {current_schema[col]}")
    
    if drifts:
        logger.warning(f"ALERT: Schema drift detected in {file_name}!")
        for drift in drifts:
            logger.warning(f"  - {drift}")
    else:
        logger.info(f"Schema validation passed for {file_name}")

def autonomous_ingestion(file_path: str):
    """
    Enhanced Ingestion Agent with Schema Drift, Multi-format, and Email Validation.
    """
    logger.info(f"--- Processing: {file_path} ---")
    
    # 1. Load Dataset (CSV or JSON)
    ext = os.path.splitext(file_path)[1].lower()
    try:
        if ext == '.csv':
            df = pd.read_csv(file_path)
        elif ext == '.json':
            df = pd.read_json(file_path)
        else:
            logger.error(f"Unsupported file format: {ext}")
            return
    except Exception as e:
        logger.error(f"Failed to load {file_path}: {e}")
        return

    # 2. Schema Drift Detection
    check_schema_drift(df, os.path.basename(file_path))

    # 3. Data Validation & Quarantining
    # Validation Logic: 
    # a. Revenue must not be null
    # b. Email must be valid format
    
    mask_revenue_ok = df["revenue"].notnull()
    mask_email_ok = df["email"].apply(validate_email)
    
    valid_mask = mask_revenue_ok & mask_email_ok
    
    valid_rows = df[valid_mask]
    invalid_rows = df[~valid_mask]
    
    # Alerting Mechanism
    if len(invalid_rows) > 0:
        logger.error(f"ALERT: {len(invalid_rows)} invalid records detected in {file_path}")
        if len(invalid_rows) / len(df) > 0.5:
             logger.critical(f"CRITICAL ALERT: Failure rate > 50% for {file_path}")

    # 4. Quarantine Bad Records
    if not invalid_rows.empty:
        file_base = os.path.basename(file_path)
        quarantine_path = f"quarantine/bad_{file_base.split('.')[0]}.csv"
        invalid_rows.to_csv(quarantine_path, index=False)
        logger.info(f"Quarantined records saved to {quarantine_path}")

    # 5. Store Valid Records
    if not valid_rows.empty:
        file_base = os.path.basename(file_path)
        processed_path = f"processed/valid_{file_base.split('.')[0]}.parquet"
        valid_rows.to_parquet(processed_path, index=False)
        logger.info(f"Valid records saved to {processed_path}")

if __name__ == "__main__":
    os.makedirs("quarantine", exist_ok=True)
    os.makedirs("processed", exist_ok=True)
    
    files_to_process = ["data/sales.csv", "data/sales_extra.json"]
    
    for f in files_to_process:
        autonomous_ingestion(f)
