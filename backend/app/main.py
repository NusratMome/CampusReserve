from fastapi import FastAPI

app = FastAPI(title="CampusReserve", version="1.0.0")


@app.get("/health/live")
def health_check():
    return {"status": "healthy"}