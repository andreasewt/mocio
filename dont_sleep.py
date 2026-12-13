import configparser
from pathlib import Path
import subprocess
import time


def parse_bool(value: str | None, default: bool = False) -> bool:
  if value is None:
    return default
  return value.strip().lower() in ("1", "true", "yes", "on")


def is_process_running(exe_value: str | Path | None) -> bool:
  if not exe_value:
    return False
  exe_name = Path(str(exe_value).strip()).name.lower()
  if not exe_name:
    return False

  creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
  try:
    proc = subprocess.run(
        ["tasklist", "/FI", f"IMAGENAME eq {exe_name}", "/FO", "CSV", "/NH"],
        capture_output=True,
        text=True,
        timeout=1.5,
        creationflags=creation_flags,
    )
    if proc.returncode != 0:
      return False
    for line in proc.stdout.splitlines():
      parts = [p.strip('"').lower() for p in line.split('","')]
      if parts and parts[0] == exe_name:
        return True
    return False
  except Exception:
    return False


def is_dont_sleep_enabled(
    ini_path: str | Path | None,
    exe_path: str | Path | None = "DontSleep.exe",
    retries: int = 3,
    delay: float = 0.05,
) -> bool:
  """Retorna True se o processo do Don't Sleep estiver rodando e by_enable=1 em [Program]."""
  if not is_process_running(exe_path):
    return False

  if not ini_path:
    return False

  path = Path(ini_path)
  if not path.exists():
    return False

  for _ in range(retries):
    try:
      parser = configparser.ConfigParser()
      parser.optionxform = str
      parser.read(path, encoding="utf-8-sig")
      if not parser.has_section("Program"):
        return False
      raw_enabled = parser.get("Program", "by_enable", fallback="0")
      return parse_bool(raw_enabled, default=False)
    except Exception:
      time.sleep(delay)

  return False