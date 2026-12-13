from datetime import datetime
from pathlib import Path
import threading

_LOCK = threading.Lock()


def write_log(
    base_dir: Path,
    file_name: str,
    max_entries: int,
    level: str,
    message: str,
    enabled: bool = True,
) -> None:
  if not enabled:
    return

  raw_name = (file_name or "mocio.log").strip() or "mocio.log"
  log_path = (
      Path(raw_name) if Path(raw_name).is_absolute() else (base_dir / raw_name)
  )
  limit = max(1, int(max_entries))
  stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
  line = f"[{stamp}] [{level.upper()}] {message}\n"

  with _LOCK:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    existing: list[str] = []
    if log_path.exists():
      try:
        existing = log_path.read_text(encoding="utf-8", errors="replace").splitlines(
            keepends=True
        )
      except OSError:
        existing = []

    existing.append(line)
    if len(existing) > limit:
      existing = existing[-limit:]

    log_path.write_text("".join(existing), encoding="utf-8")