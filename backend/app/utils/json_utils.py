import json
from typing import Any


def dumps(data: Any) -> str:
    return json.dumps(data, default=str)


def loads(raw: str | None) -> Any:
    if not raw:
        return None
    return json.loads(raw)
