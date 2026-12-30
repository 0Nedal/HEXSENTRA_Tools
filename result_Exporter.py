import json
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"


def save_result(tool_name, data, output_path=None):
    """Save a tool result as readable JSON and return the created path."""
    target = Path(output_path).expanduser() if output_path else None
    if target is None:
        RESULTS_DIR.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        target = RESULTS_DIR / f"{tool_name}_{stamp}.json"
    else:
        target.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "tool": tool_name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "result": data,
    }
    target.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )
    return target
