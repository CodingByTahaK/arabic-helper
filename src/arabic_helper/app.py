"""The web app: the page at / and POST /api/tashkil (contracts/http-api.md).

Request text and results are never logged or stored (FR-010). The model is called as
`model.predict(...)` so tests can replace it.
"""

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from arabic_helper import model
from arabic_helper.text import (
    MAX_LENGTH,
    Letter,
    check_input,
    join_letters,
    merge_marks,
    split_letters,
)

STATIC_DIR = Path(__file__).parent / "static"
log = logging.getLogger("arabic_helper")

GETTING_STARTED = {
    "en": "Paste some Arabic text above, then press Add vowels.",
    "ar": "الصق نصًّا عربيًّا في الأعلى، ثم اضغط «أضف التشكيل».",
}

ERROR_MESSAGE = {
    "en": "Something went wrong while adding vowels. Please try again.",
    "ar": "حدث خطأ أثناء إضافة التشكيل. يُرجى المحاولة مرة أخرى.",
}

app = FastAPI(title="Arabic Helper", docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class TashkilRequest(BaseModel):
    text: str


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


def add_vowels(text: str) -> str:
    """The input with the model's marks added, keeping every mark the user typed."""
    user = split_letters(text)
    bare = "".join(letter.char for letter in user)
    predicted = iter(split_letters(model.predict(bare)))
    # A mark at the very start of the text has no letter (char ""), so the model's output has
    # nothing in that position. Give it an empty letter so both lists line up.
    aligned = [Letter("") if letter.char == "" else next(predicted) for letter in user]
    return join_letters(merge_marks(user, aligned))


def arabic_digits(number: int) -> str:
    return str(number).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def too_long_message(length: int) -> dict:
    return {
        "en": (
            f"This text has {length:,} characters. The limit is {MAX_LENGTH:,}. "
            "Please shorten it; nothing was cut off."
        ),
        "ar": (
            f"يحتوي هذا النص على {arabic_digits(length)} حرفًا، "
            f"والحد الأقصى {arabic_digits(MAX_LENGTH)}. يُرجى تقصيره؛ لم يُحذف شيء."
        ),
    }


@app.post("/api/tashkil")
def tashkil(request: TashkilRequest):
    status = check_input(request.text)
    if status in ("empty", "no_arabic"):
        return {"status": status, "message": GETTING_STARTED}
    if status == "too_long":
        length = len(request.text)
        return {
            "status": status,
            "length": length,
            "limit": MAX_LENGTH,
            "message": too_long_message(length),
        }
    try:
        result = add_vowels(request.text)
    except Exception as error:
        # Only the error type is logged: the message or traceback could contain the user's text.
        log.error("Adding vowels failed: %s", type(error).__name__)
        return JSONResponse(status_code=500, content={"status": "error", "message": ERROR_MESSAGE})
    return {"status": "ok", "result": result}
