"""Generate synthetic transaction traffic against the running API."""
from __future__ import annotations
import argparse, json, random, urllib.request
from datetime import datetime, timezone

def post(url: str, payload: dict):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type":"application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--count", type=int, default=25)
    args=parser.parse_args()
    for i in range(args.count):
        risky = i % 7 == 0
        payload = {
            "external_id": f"load-txn-{i}-{random.randint(1000,9999)}",
            "account_id": f"acct-{i % 8}",
            "amount": 7500 if risky else round(random.uniform(5, 300), 2),
            "currency": "USD",
            "merchant_id": "merchant-load",
            "merchant_category": "electronics" if risky else "grocery",
            "country": "US",
            "device_id": f"device-new-{i}" if risky else f"device-known-{i%5}",
            "ip_country": "RU" if risky else "US",
            "channel": "web",
            "event_time": datetime.now(timezone.utc).isoformat(),
        }
        result = post(args.base_url + "/api/v1/transactions", payload)
        print(payload["external_id"], result["risk_decision"]["decision"] if result.get("risk_decision") else "QUEUED")

if __name__ == "__main__": main()
