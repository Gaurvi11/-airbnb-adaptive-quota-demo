# Airbnb — Adaptive Traffic Management Demo

Companion code for **Day 48/91 | The Incident: Airbnb**

This is a local, illustrative simulation inspired by Airbnb's real evolution
of their key-value store "Mussel" from a static, fixed-quota rate limiter
into an adaptive, type-aware traffic management system for peak-demand
events.

## The idea

During peak traffic (holidays, big travel weekends), a shared system has to
serve both everyday user traffic AND heavier, less time-sensitive traffic
(bulk uploads, scraping-style bursts) at the same time. A rate limiter that
treats all traffic the same can let heavy traffic silently crowd out the
traffic that actually matters.

This demo runs the same burst — one heavy "bulk" client arriving first,
followed by normal holiday-traffic clients — through two strategies:

| Naive (fixed quota)                              | Adaptive (type-aware)                              |
|-----------------------------------------------------|-------------------------------------------------------|
| Same quota applies to every client, regardless of type | Bulk traffic is hard-capped to a small reserved slice   |
| Whoever arrives first can consume shared capacity      | Normal traffic is prioritized regardless of arrival order |
| Normal traffic can get starved by bulk traffic          | Normal traffic gets nearly 3x better success rate        |

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
python3 -m pip install flask requests
```

## Run it

**Terminal 1 — start the app:**
```bash
python3 app.py
```

**Terminal 2 — run the simulated peak-traffic burst:**
```bash
python3 load_test.py
```

You'll see the same burst run through both strategies, and the very
different share of "normal" traffic that actually gets served in each case.

## Try it live

```bash
curl -X POST http://localhost:7500/request/adaptive \
  -H "Content-Type: application/json" \
  -d '{"client_id": "bulk-client-1", "client_type": "bulk"}'

curl http://localhost:7500/status
```
