import asyncio, aiofiles, logging
from replay import Message

logger = logging.getLogger("processor")

class MidPriceProcessor:
    def __init__(self, queue_manager, latency_threshold_ms=20, mode="historical"):
        self.qm, self.latency_threshold_ms, self.mode = queue_manager, latency_threshold_ms, mode

    async def _consume_loop(self, idx: int):
        while True:
            msg = await self.qm.pop()
            if msg is None:
                return
            await self._handle_message(msg)

    async def _handle_message(self, msg: Message):
        if self.mode == "historical" and msg.latency > self.latency_threshold_ms:
            async with aiofiles.open("errors.log", "a") as ef:
                await ef.write(f"No mid price at {msg.timestamp} as latency {msg.latency}ms > {self.latency_threshold_ms}ms\n")
            return
        mid = 0.5 * (msg.bid + msg.ask)
        async with aiofiles.open("mid_prices.log", "a") as mf:
            await mf.write(f"{msg.timestamp}, {mid}\n")
