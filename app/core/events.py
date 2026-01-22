import asyncio
from typing import Any

# Global queue for INS events
# In a production distributed environment, this would be Redis/RabbitMQ.
# For this Step 2 integration, we use an in-memory asyncio queue.
ins_queue: asyncio.Queue = asyncio.Queue()
