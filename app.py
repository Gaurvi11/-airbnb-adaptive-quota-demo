"""
Airbnb "Mussel" adaptive traffic management demo (illustrative, local-only
simulation).

Simulates a shared key-value store with limited total capacity, hit by two
kinds of traffic at once during a peak event:

  - "normal" clients: everyday holiday-traffic reads/writes -- the traffic
    that actually matters to the user experience.
  - "bulk" clients: heavy, non-urgent traffic (bulk uploads, scraping-style
    bursts) that can crowd out normal traffic if left unchecked.

Two admission strategies over the SAME shared capacity:

  /request/naive     -> a single FIXED quota applies equally to every
                         client regardless of type. If a bulk client
                         arrives first and consumes its quota, it can still
                         eat a large share of shared capacity before normal
                         traffic ever gets a turn.

  /request/adaptive   -> type-aware admission. Bulk clients are capped to a
                         small reserved slice of capacity, no matter how
                         much total capacity remains. Normal clients are
                         always admitted as long as ANY shared capacity is
                         left -- protecting the traffic that matters most.

GET /status returns current usage for both modes.
POST /reset restores everything to a clean baseline.
"""

from flask import Flask, request, jsonify

app = Flask(__name__)

SYSTEM_CAPACITY = 100          # total requests the system can healthily serve per wave
NAIVE_FIXED_QUOTA = 70         # same quota applied to every client, regardless of type
ADAPTIVE_BULK_RESERVED_LIMIT = 20  # bulk-type clients hard-capped here, protecting the rest for normal traffic

# naive state
naive_slots_used = 0
naive_client_usage = {}

# adaptive state
adaptive_slots_used = 0
adaptive_bulk_slots_used = 0


@app.route("/request/naive", methods=["POST"])
def request_naive():
    global naive_slots_used

    data = request.get_json()
    client_id = data["client_id"]

    used = naive_client_usage.get(client_id, 0)
    if used >= NAIVE_FIXED_QUOTA:
        return jsonify({"mode": "naive", "client_id": client_id, "status": "quota_exceeded"}), 429

    if naive_slots_used >= SYSTEM_CAPACITY:
        return jsonify({"mode": "naive", "client_id": client_id, "status": "system_full"}), 503

    naive_client_usage[client_id] = used + 1
    naive_slots_used += 1
    return jsonify({"mode": "naive", "client_id": client_id, "status": "success"})


@app.route("/request/adaptive", methods=["POST"])
def request_adaptive():
    global adaptive_slots_used, adaptive_bulk_slots_used

    data = request.get_json()
    client_id = data["client_id"]
    client_type = data.get("client_type", "normal")

    if client_type == "bulk":
        if adaptive_bulk_slots_used >= ADAPTIVE_BULK_RESERVED_LIMIT:
            return jsonify({"mode": "adaptive", "client_id": client_id, "status": "bulk_limit_reached"}), 429
        if adaptive_slots_used >= SYSTEM_CAPACITY:
            return jsonify({"mode": "adaptive", "client_id": client_id, "status": "system_full"}), 503
        adaptive_bulk_slots_used += 1
        adaptive_slots_used += 1
        return jsonify({"mode": "adaptive", "client_id": client_id, "status": "success"})

    # normal traffic is always admitted as long as any shared capacity remains
    if adaptive_slots_used >= SYSTEM_CAPACITY:
        return jsonify({"mode": "adaptive", "client_id": client_id, "status": "system_full"}), 503

    adaptive_slots_used += 1
    return jsonify({"mode": "adaptive", "client_id": client_id, "status": "success"})


@app.route("/status", methods=["GET"])
def status():
    return jsonify({
        "naive": {
            "slots_used": naive_slots_used,
            "capacity": SYSTEM_CAPACITY,
        },
        "adaptive": {
            "slots_used": adaptive_slots_used,
            "bulk_slots_used": adaptive_bulk_slots_used,
            "capacity": SYSTEM_CAPACITY,
        },
    })


@app.route("/reset", methods=["POST"])
def reset():
    global naive_slots_used, naive_client_usage, adaptive_slots_used, adaptive_bulk_slots_used
    naive_slots_used = 0
    naive_client_usage = {}
    adaptive_slots_used = 0
    adaptive_bulk_slots_used = 0
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7500, debug=True)
