# 🧩 Python Engineer Technical Assessment (MVP Implementation)

This repository contains a **minimal but complete MVP** implementation of the Python Engineer Technical Assessment.  
The goal is to demonstrate asynchronous data replay (historical + live), message queuing, and real-time mid-price computation with clean, modular Python code.

## 🚀 Overview

The project implements:

- **Replay abstraction** for both historical (CSV-based) and live (WebSocket or simulator) data streams.  
- **Asynchronous message queue** (`asyncio.Queue`) to handle high throughput with backpressure.  
- **Dynamic mode selection** (`historical` or `live`) via CLI.  
- **Mid-price processor** that consumes messages, computes mid prices, and writes structured logs.  
- **Latency filtering** for historical replay mode.  
- **Structured logging**, clean modular code, and basic error handling.

## 🧱 Architecture

```
main.py
│
├── replay.py          # Defines ReplaySource, HistoricalReplay, LiveReplay
├── queue_manager.py   # Asynchronous queue abstraction
├── processor.py       # MidPriceProcessor consuming queue data
├── logging_config.py  # Centralized logging setup
├── historical_sample.csv  # Example historical dataset
└── live_sample.csv        # Example live dataset
```

**Data flow:**
```
ReplaySource (historical/live)
     ↓
   QueueManager (asyncio.Queue)
     ↓
MidPriceProcessor → mid_prices.log / errors.log
```

## ⚙️ Requirements

- Python **3.10+** (3.12 recommended)
- Install dependencies:
  ```bash
  pip install -r requirements.txt
  ```

Dependencies include:
- `aiohttp` — for WebSocket simulation
- `aiofiles` — for async file writing
- `python-dateutil` — for timestamp parsing
- `fastapi`, `uvicorn` — optional (for extending to REST API)

## 🏃‍♂️ How to Run

### 1️⃣ Run Historical Replay

```bash
python main.py --mode historical
```

This reads data from `historical_sample.csv`, replays it respecting `timestamp + latency`, and computes mid prices.

Output files:
- `mid_prices.log` — computed mid prices  
- `errors.log` — skipped messages due to high latency  

### 2️⃣ Run Live Replay (Simulated)

```bash
python main.py --mode live
```

This reads from `live_sample.csv` (or generates random data if omitted) and streams messages in real time.

Optional arguments:
```bash
--historical-csv PATH      # Custom CSV for historical mode
--live-csv PATH            # CSV for simulated live mode
--latency-threshold INT    # Skip messages above this latency (default 20 ms)
--queue-size INT           # Async queue size (default 10000)
--live-rate FLOAT          # Delay between simulated live messages (default 0.01s)
```

## 🧮 Mid-Price Calculation

Formula:
```
mid_price = 0.5 * (bid_price + ask_price)
```

Output format (`mid_prices.log`):
```
2025-01-01 00:00:00.120, 200.500000
```

If a message in historical mode has latency above `LATENCY_THRESHOLD`:
```
No mid price at 2025-01-01T00:00:01.000000 as latency 30ms > 20ms
```
→ written to `errors.log`

## 🧰 Queue Design

This MVP uses `asyncio.Queue`, which supports:
- Thousands of messages per second
- Built-in backpressure (`await put()` blocks when full)
- Simple in-memory multi-task consumption

> For production or distributed systems, replace it with **Redis Streams**, **Kafka**, or **RabbitMQ**.

## 🧩 Extending the Project

You can easily extend this MVP:

- Add **FastAPI endpoints** for dynamic mode switching (`/mode`)
- Add **state persistence** to resume historical replay after switching modes
- Replace local queue with **Redis** or **Kafka**
- Implement **batch writing** for performance
- Add **unit tests** with `pytest`
- Introduce **metrics** (Prometheus / Grafana)

## 📂 Example CSV Format

```csv
timestamp,latency,bid,ask
2025-01-01 00:00:00.000,120,200.0,201.0
2025-01-01 00:00:00.200,1,199.8,201.2
2025-01-01 00:00:00.700,10,200.2,201.0
```

## 🧠 Notes

- The historical replay orders messages by `timestamp + latency` (effective arrival time).  
- Both replay modes share the same interface (`ReplaySource`).  
- Asynchronous consumers allow parallel mid-price computation.  
- Logging is fully asynchronous and non-blocking.

## ✅ Deliverables Summary

| Component | Status |
|------------|---------|
| Unified Replay Abstraction | ✅ |
| Async Queue with Backpressure | ✅ |
| Historical Replay (timestamp + latency) | ✅ |
| Live Replay (simulated) | ✅ |
| Mode Switching (CLI) | ✅ |
| Latency Filtering | ✅ |
| Logging / Error Handling | ✅ |
| Clean, Modular Code | ✅ |
| README / Requirements | ✅ |

