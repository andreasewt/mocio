import configparser
from pathlib import Path
import time


def parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def is_dont_sleep_enabled(ini_path: str | Path | None, retries: int = 3, delay: float = 0.05) -> bool:
    """Retorna True se o DontSleep.ini existir e estiver habilitado em [Program]."""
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