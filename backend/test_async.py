import sys
import os
import asyncio
import httpx

sys.path.insert(0, "d:/Siksha Nigrani/backend")
from app.main import app

async def main():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        r = await client.get("/health")
        print("Async status:", r.status_code, r.json())

if __name__ == "__main__":
    asyncio.run(main())
