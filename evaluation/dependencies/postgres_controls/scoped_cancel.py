"""Require propagation from a blocked pooled read in the synthetic lab."""

import asyncio


async def cancel_blocked(read, observe):
    task = asyncio.create_task(read())
    try:
        await observe()
        if not task.cancel():
            raise RuntimeError("read already finished")
        await asyncio.wait({task})
        if not task.cancelled():
            raise RuntimeError("read did not propagate cancellation")
    finally:
        if not task.done():
            task.cancel()
        await asyncio.gather(task, return_exceptions=True)
