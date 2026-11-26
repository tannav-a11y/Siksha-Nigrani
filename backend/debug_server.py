import sys
import asyncio
import logging

sys.path.insert(0, "d:/Siksha Nigrani/backend")
import uvicorn
from app.main import app

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

async def run_srv():
    print("Configuring uvicorn server with WindowsSelectorEventLoopPolicy...", flush=True)
    config = uvicorn.Config(app, host="127.0.0.1", port=8000, log_level="info", loop="asyncio")
    server = uvicorn.Server(config)
    print("Calling server.serve()...", flush=True)
    await server.serve()

if __name__ == "__main__":
    asyncio.run(run_srv())
