"""The start command: `uv run arabic-helper` (constitution VII)."""

import uvicorn

from arabic_helper.download import ensure_model
from arabic_helper.settings import port

HOST = "127.0.0.1"  # this computer only


def main() -> None:
    ensure_model()  # downloads the model on the first run only; needs internet once
    url = f"http://{HOST}:{port()}"
    print(f"Arabic Helper is running at {url}  (press Ctrl+C to stop)", flush=True)
    uvicorn.run("arabic_helper.app:app", host=HOST, port=port(), log_level="warning")


if __name__ == "__main__":
    main()
