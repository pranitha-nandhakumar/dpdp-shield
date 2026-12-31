"""Detection service. Stateless: it has no database and never writes or logs request text."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.exception_handler(RequestValidationError)
async def safe_validation_error(request: Request, exc: RequestValidationError):
    # FastAPI's default response echoes the submitted input, so replace it.
    return JSONResponse(status_code=422, content={"error": {
        "code": "VALIDATION_ERROR", "message": "Invalid request.", "details": []}})


@app.get("/health")
def health():
    return {"status": "ok"}
