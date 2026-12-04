from fastapi import FastAPI

app = FastAPI(telemetry={"logs": False})

@app.get("/health")

async def check_health():
    return {"status": "ok"}