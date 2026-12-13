import configparser
import copy
import ctypes
from ctypes import wintypes
import msvcrt
from pathlib import Path
import sys
import threading

_INI_CACHE: dict = {
    "path": None,
    "mtime_ns": None,
    "size": None,
    "parser": None,
}

BASE_DIR = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parent
)
PATH_INI = BASE_DIR / "mocio.ini"

DEFAULTS = {
    "MONITOR": {
        "time": "600",
        "poll_interval": "2.0",
        "return_tolerance": "3.0",
        "cooldown_seg": "5.0",
        "disable_power_on_idle": "true",
        "enable_power_on_return": "true",
        "dont_sleep_enabled": "true",
        "dont_sleep_exe": "DontSleep_x64_p.exe",
        "dont_sleep_ini": "",
    },
    "TV": {
        "ip": "192.168.15.26",
        "mac": "",
        "port": "8002",
        "nome_app": "PCMS-Control",
        "token": "",
        "timeout_ws": "2.0",
        "key_power": "KEY_POWER",
        "skip_if_standby": "true",
        "skip_if_art_on": "true",
    },
    "TRAY": {
        "on_tray": "true",
        "icon_path": "mocio.ico",
        "name": "mocio",
    },
    "LOCK": {
        "file": "mocio.lock",
        "enabled": "true",
    },
    "LOG": {
        "enabled": "true",
        "file": "mocio.log",
        "max_entries": "500",
    },
}


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]


user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
kernel32.GetTickCount64.restype = ctypes.c_ulonglong


def _parse_bool(raw: str | None, fallback: bool) -> bool:
    if raw is None:
        return fallback
    val = raw.strip().lower()
    if val in ("true", "yes", "sim", "on", "1"):
        return True
    if val in ("false", "no", "nao", "não", "off", "0"):
        return False
    return fallback


def _parse_float(raw: str | None, fallback: float, min_val: float | None = None) -> float:
    if raw is None:
        return fallback
    try:
        val = float(raw.strip().replace(",", "."))
        if min_val is not None and val < min_val:
            return fallback
        return val
    except ValueError:
        return fallback


def _parse_int(raw: str | None, fallback: int, min_val: int | None = None) -> int:
    if raw is None:
        return fallback
    try:
        val = int(raw.strip())
        if min_val is not None and val < min_val:
            return fallback
        return val
    except ValueError:
        return fallback


def _apply_defaults(cfg: configparser.ConfigParser) -> configparser.ConfigParser:
    for section, keys in DEFAULTS.items():
        if section not in cfg:
            cfg[section] = {}
        for key, val in keys.items():
            if key not in cfg[section]:
                cfg[section][key] = val
    return cfg


def read_ini_cached(ini_path: Path = PATH_INI) -> configparser.ConfigParser:
    resolved = ini_path.resolve()
    try:
        stat = resolved.stat()
        mtime_ns = stat.st_mtime_ns
        size = stat.st_size
    except OSError:
        mtime_ns = None
        size = None

    if (
        mtime_ns is not None
        and _INI_CACHE["path"] == resolved
        and _INI_CACHE["mtime_ns"] == mtime_ns
        and _INI_CACHE["size"] == size
        and _INI_CACHE["parser"] is not None
    ):
        return copy.deepcopy(_INI_CACHE["parser"])

    parser = configparser.ConfigParser()
    if resolved.exists():
        parser.read(resolved, encoding="utf-8")
    _apply_defaults(parser)

    if mtime_ns is not None:
        _INI_CACHE["path"] = resolved
        _INI_CACHE["mtime_ns"] = mtime_ns
        _INI_CACHE["size"] = size
        _INI_CACHE["parser"] = copy.deepcopy(parser)
    return parser


def read_ini() -> configparser.ConfigParser:
    return read_ini_cached(PATH_INI)


def get_idle_seconds() -> float:
    lii = LASTINPUTINFO(cbSize=ctypes.sizeof(LASTINPUTINFO))
    if not user32.GetLastInputInfo(ctypes.byref(lii)):
        return 0.0
    now_32 = int(kernel32.GetTickCount64()) & 0xFFFFFFFF
    last_32 = int(lii.dwTime)
    delta = (
        (now_32 - last_32)
        if now_32 >= last_32
        else ((0x100000000 - last_32) + now_32)
    )
    return max(0.0, delta / 1000.0)


def monitor_loop(stop_event: threading.Event, tray_icon=None) -> None:
    import time
    import dont_sleep
    import tv_ctrl
    from logger_util import write_log

    state = 1
    last_action_ts = 0.0

    while not stop_event.is_set():
        cfg = read_ini_cached(PATH_INI)
        mon = cfg["MONITOR"]
        limit = _parse_float(mon.get("time"), 600.0, min_val=0.0)
        poll = _parse_float(mon.get("poll_interval"), 2.0, min_val=0.2)
        tol = _parse_float(mon.get("return_tolerance"), 3.0, min_val=0.0)
        cooldown = _parse_float(mon.get("cooldown_seg"), 5.0, min_val=0.0)
        disable_idle = _parse_bool(mon.get("disable_power_on_idle"), True)
        enable_return = _parse_bool(mon.get("enable_power_on_return"), True)
        ds_enabled = _parse_bool(mon.get("dont_sleep_enabled"), True)
        ds_exe = (mon.get("dont_sleep_exe") or "").strip()
        ds_ini = (mon.get("dont_sleep_ini") or "").strip()

        log_sec = cfg["LOG"]
        log_enabled = _parse_bool(log_sec.get("enabled"), True)
        log_file = (log_sec.get("file") or "mocio.log").strip() or "mocio.log"
        log_max = _parse_int(log_sec.get("max_entries"), 500, min_val=1)

        idle = get_idle_seconds()
        new_state = state

        if limit > 0 and state == 1 and idle >= limit:
            new_state = 0
        elif state == 0 and idle < tol:
            new_state = 1

        if new_state != state:
            state = new_state
            now = time.time()
            should_act = (state == 0 and not disable_idle) or (state == 1 and enable_return)
            ds_blocked = ds_enabled and dont_sleep.is_dont_sleep_enabled(ds_ini, ds_exe)

            write_log(
                BASE_DIR,
                log_file,
                log_max,
                "INFO",
                f"state={state} idle={idle:.1f}s should_act={should_act} ds_blocked={ds_blocked}",
                enabled=log_enabled,
            )

            if ds_blocked:
                write_log(
                    BASE_DIR,
                    log_file,
                    log_max,
                    "INFO",
                    f"blocked by Don't Sleep exe={ds_exe or 'DontSleep_x64_p.exe'} ini={ds_ini}",
                    enabled=log_enabled,
                )

            if should_act and not ds_blocked and (now - last_action_ts) >= cooldown:
                ok = tv_ctrl.execute_power_action(dict(cfg["TV"]), is_idle=(state == 0))
                write_log(
                    BASE_DIR,
                    log_file,
                    log_max,
                    "INFO" if ok else "WARN",
                    f"power_action is_idle={state == 0} result={ok}",
                    enabled=log_enabled,
                )
                if ok:
                    last_action_ts = time.time()

        if tray_icon is not None:
            name = cfg["TRAY"].get("name", "mocio").strip() or "mocio"
            status = "Active (1)" if state == 1 else "Idle (0)"
            tray_icon.title = f"{name} - {status} | {limit:g}s"

        stop_event.wait(poll)


def main() -> None:
    cfg = read_ini_cached(PATH_INI)
    lock_sec = cfg["LOCK"]
    lock_file = None

    if _parse_bool(lock_sec.get("enabled"), True):
        raw_lock = lock_sec.get("file", "mocio.lock").strip() or "mocio.lock"
        lpath = (
            Path(raw_lock) if Path(raw_lock).is_absolute() else (BASE_DIR / raw_lock)
        )
        lock_file = open(lpath, "a+", encoding="utf-8")
        try:
            lock_file.seek(0)
            if lock_file.tell() == 0:
                lock_file.write("0")
                lock_file.flush()
            lock_file.seek(0)
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            lock_file.close()
            sys.exit(0)

    stop_event = threading.Event()
    on_tray = _parse_bool(cfg["TRAY"].get("on_tray"), True)

    try:
        if on_tray:
            import tray_ui

            tray_ui.start_tray(
                PATH_INI,
                BASE_DIR,
                read_ini,
                lambda ic: monitor_loop(stop_event, ic),
                stop_event,
            )
        else:
            monitor_loop(stop_event, None)
    except KeyboardInterrupt:
        stop_event.set()
    finally:
        stop_event.set()
        if lock_file:
            try:
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
                lock_file.close()
            except OSError:
                pass


if __name__ == "__main__":
    main()