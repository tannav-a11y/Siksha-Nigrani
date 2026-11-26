import sys
sys.path.insert(0, "d:/Siksha Nigrani/backend")
import uvicorn
from app.main import app

if __name__ == "__main__":
    print("Starting uvicorn server on http://127.0.0.1:8000 ...", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
