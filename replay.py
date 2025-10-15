import asyncio, csv, json, random, logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import AsyncIterator, Dict, Optional
# import aiohttp
from dateutil import parser

logger = logging.getLogger("replay")

@dataclass
class Message:
    timestamp: datetime
    latency: int
    bid: float
    ask: float
    raw: Dict

class ReplaySource:
    async def connect(self): ...
    async def read(self) -> AsyncIterator[Message]: ...
    async def close(self): pass

class HistoricalReplay(ReplaySource):
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self._rows = []

    async def connect(self):
        with open(self.csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for r in reader:
                ts = parser.parse(r["timestamp"])
                latency = int(float(r.get("latency") or 0))
                bid, ask = float(r["bid_price"]), float(r["ask_price"])
                self._rows.append({"timestamp": ts, "latency": latency, "bid_price": bid, "ask_price": ask})
        self._rows.sort(key=lambda r: r["timestamp"] + timedelta(milliseconds=r["latency"]))
        logger.info("Loaded %d historical rows", len(self._rows))

    async def read(self):
        prev_eff = None
        for r in self._rows:
            eff = r["timestamp"] + timedelta(milliseconds=r["latency"])
            delay = (eff - prev_eff).total_seconds() if prev_eff else 0
            if delay > 0:
                await asyncio.sleep(delay)
            yield Message(timestamp=r["timestamp"], latency=r["latency"], bid=r["bid_price"], ask=r["ask_price"], raw=r)
            prev_eff = eff

class LiveReplay(ReplaySource):
    def __init__(self, ws_url: Optional[str] = None, simulate_csv: Optional[str] = None, rate: float = 0.01):
        self.ws_url, self.simulate_csv, self.rate = ws_url, simulate_csv, rate
        self._session, self._stopped = None, False

    async def connect(self):
        if self.ws_url:
            logger.info("aiohttp required for live websocket, but not implemented in this example.")
            # self._session = aiohttp.ClientSession()
        elif self.simulate_csv:
            logger.info("Simulating live from CSV %s", self.simulate_csv)
            logger.info("aiohttp required for live websocket, but not implemented in this example.")

    async def read(self):
        if self.simulate_csv:
            with open(self.simulate_csv, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for r in reader:
                    yield Message(parser.parse(r["timestamp"]), int(r["latency"]), float(r["bid_price"]), float(r["ask_price"]), r)
                    await asyncio.sleep(self.rate)
        else:
            while not self._stopped:
                now = datetime.utcnow()
                bid = round(200 + random.uniform(-1, 1), 4)
                ask = round(bid + random.uniform(0.01, 0.5), 4)
                yield Message(now, 0, bid, ask, {"gen": True})
                await asyncio.sleep(self.rate)

    async def close(self):
        self._stopped = True
        if self._session: await self._session.close()
