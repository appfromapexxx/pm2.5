import hashlib
import os
import sqlite3

import requests

DB_PATH = "DataBasePM25.sqlite"
MD5_PATH = "old_md5.txt"

BASE_URL = "https://data.moenv.gov.tw/api/v2"
DATASET = os.getenv("MOENV_DATASET", "aqx_p_432")
API_URL = os.getenv("MOENV_API_URL", f"{BASE_URL}/{DATASET}")
API_KEY = os.getenv("MOENV_API_KEY", "")
SSL_VERIFY = os.getenv("MOENV_SSL_VERIFY", "1").strip().lower() not in {
    "0",
    "false",
    "no",
}


def load_old_md5(path):
    if not os.path.exists(path):
        return ""
    with open(path, "r", encoding="utf-8") as file:
        return file.read().strip()


def save_md5(path, value):
    with open(path, "w", encoding="utf-8") as file:
        file.write(value)


def extract_records(payload):
    if isinstance(payload, list):
        return payload
    if not isinstance(payload, dict):
        return []
    if "records" in payload:
        return payload["records"]
    if "Records" in payload:
        return payload["Records"]
    result = payload.get("result")
    if isinstance(result, dict) and "records" in result:
        return result["records"]
    return []


def extract_site_name(record):
    for key in ("SiteName", "site_name", "sitename", "Site"):
        value = record.get(key)
        if value:
            return str(value).strip()
    return None


def normalize_pm25(value):
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip()
    if not text or text.upper() == "ND":
        return None
    try:
        return int(float(text))
    except ValueError:
        return None


def main():
    if not API_KEY:
        print("MOENV_API_KEY is not set; the API may reject the request.")

    params = {
        "limit": 1000,
        "format": "JSON",
    }
    if API_KEY:
        params["api_key"] = API_KEY

    try:
        response = requests.get(API_URL, params=params, timeout=30, verify=SSL_VERIFY)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise SystemExit(f"Request failed: {exc}")

    new_md5 = hashlib.md5(response.content).hexdigest()
    old_md5 = load_old_md5(MD5_PATH)

    try:
        payload = response.json()
    except ValueError as exc:
        raise SystemExit(f"API response is not JSON: {exc}")

    records = extract_records(payload)
    if not records:
        raise SystemExit("No records found in API response. Check API key or dataset.")

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS TablePM25 (
                "no" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL UNIQUE,
                "SiteName" TEXT NOT NULL,
                "PM25" INTEGER
            )
            """
        )

        if new_md5 != old_md5:
            print("Data already updated...")
            save_md5(MD5_PATH, new_md5)
            cursor.execute("DELETE FROM TablePM25")
            rows = []
            for record in records:
                if not isinstance(record, dict):
                    continue
                site_name = extract_site_name(record)
                pm25 = normalize_pm25(
                    record.get("PM2.5")
                    or record.get("pm2.5")
                    or record.get("PM25")
                    or record.get("pm25")
                )
                if not site_name:
                    continue
                rows.append((site_name, pm25))
                display = pm25 if pm25 is not None else "N/A"
                print(f"地點:{site_name}   PM2.5: {display}")
            cursor.executemany(
                "INSERT INTO TablePM25 (SiteName, PM25) VALUES (?, ?)", rows
            )
            conn.commit()
        else:
            print("website not update, data form the old database...")
            for site_name, pm25 in conn.execute(
                "SELECT SiteName, PM25 FROM TablePM25"
            ):
                display = pm25 if pm25 is not None else "N/A"
                print(f"地點:{site_name}   PM2.5: {display}")


if __name__ == "__main__":
    main()
