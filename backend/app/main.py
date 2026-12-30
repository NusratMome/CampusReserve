from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.admin import router as admin_router
from app.api.events import router as events_router
from app.api.reservations import router as reservations_router


app = FastAPI(title="CampusReserve", version="1.0.0")

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(admin_router)
app.include_router(events_router)
app.include_router(reservations_router)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    errors = [
        {
            "loc": error["loc"],
            "msg": error["msg"],
            "type": error["type"]
        }
        for error in exc.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={"detail": errors}
    )


@app.get("/health/live")
def health_check():
    return {"status": "healthy"}