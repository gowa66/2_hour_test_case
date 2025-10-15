import asyncio, argparse, logging, signal
from logging_config import configure_root_logger
from queue_manager import QueueManager
from replay import HistoricalReplay, LiveReplay
from processor import MidPriceProcessor

configure_root_logger(logging.INFO)
logger = logging.getLogger("main")

async def produce_from_source(source, qm):
    await source.connect()
    async for msg in source.read():
        await qm.push(msg)
    for _ in range(1):
        await qm.push(None)

async def main_async(args):
    qm = QueueManager()
    source = HistoricalReplay(args.historical_csv) if args.mode == "historical" else LiveReplay(simulate_csv=args.live_csv)
    proc = MidPriceProcessor(qm, latency_threshold_ms=args.latency_threshold, mode=args.mode)
    prod = asyncio.create_task(produce_from_source(source, qm))
    cons = asyncio.create_task(proc._consume_loop(0))
    await asyncio.wait([prod, cons])

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["historical", "live"], default="historical")
    p.add_argument("--historical-csv", default="historical_data.csv")
    p.add_argument("--live-csv", default="live_data.csv")
    p.add_argument("--latency-threshold", type=int, default=20)
    return p.parse_args()

if __name__ == "__main__":
    args = parse_args()
    asyncio.run(main_async(args))
