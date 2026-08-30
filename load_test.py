"""
Simulates a peak-demand burst where a heavy "bulk" client (think: a
scraping bot or a bulk upload job) hits the system right as normal
holiday-traffic users are also trying to get through.

Sequence (same for both modes):
  1. One bulk client sends 150 requests.
  2. Four normal clients each send 30 requests (120 total).

Runs this sequence through BOTH the naive fixed-quota endpoint and the
adaptive, type-aware endpoint, so we can compare how much of the important
"normal" traffic actually gets served in each case.
"""

import requests

BASE_URL = "http://localhost:7500"

BULK_REQUESTS = 150
NUM_NORMAL_CLIENTS = 4
REQUESTS_PER_NORMAL_CLIENT = 30


def run_wave(strategy: str):
    print(f"\n--- {strategy.upper()} strategy ---")

    print(f"Bulk client sends {BULK_REQUESTS} requests first...")
    bulk_success = 0
    for _ in range(BULK_REQUESTS):
        r = requests.post(f"{BASE_URL}/request/{strategy}", json={
            "client_id": "bulk-client-1", "client_type": "bulk",
        })
        if r.json()["status"] == "success":
            bulk_success += 1

    print(f"Then {NUM_NORMAL_CLIENTS} normal clients send {REQUESTS_PER_NORMAL_CLIENT} requests each...")
    normal_success = 0
    normal_total = 0
    for c in range(NUM_NORMAL_CLIENTS):
        for _ in range(REQUESTS_PER_NORMAL_CLIENT):
            normal_total += 1
            r = requests.post(f"{BASE_URL}/request/{strategy}", json={
                "client_id": f"normal-client-{c}", "client_type": "normal",
            })
            if r.json()["status"] == "success":
                normal_success += 1

    print(f"Bulk client:   {bulk_success}/{BULK_REQUESTS} succeeded")
    print(f"Normal clients: {normal_success}/{normal_total} succeeded "
          f"({normal_success / normal_total:.0%})")


if __name__ == "__main__":
    print("Resetting state...")
    requests.post(f"{BASE_URL}/reset")
    run_wave("naive")

    print("\nResetting state...")
    requests.post(f"{BASE_URL}/reset")
    run_wave("adaptive")
