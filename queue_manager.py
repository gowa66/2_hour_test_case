import asyncio
import logging

logger = logging.getLogger("queue_manager")

class QueueManager:
    def __init__(self, maxsize: int = 10000):
        self._queue = asyncio.Queue(maxsize=maxsize)

    async def push(self, item):
        await self._queue.put(item)
        logger.debug("Pushed item to queue; size=%d", self._queue.qsize())

    async def pop(self):
        item = await self._queue.get()
        self._queue.task_done()
        logger.debug("Popped item from queue; size=%d", self._queue.qsize())
        return item

    def qsize(self):
        return self._queue.qsize()
