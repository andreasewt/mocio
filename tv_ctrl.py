import json
from pathlib import Path
import ssl
import time
import urllib.request


def _is_true(raw: str | None, fallback: bool) -> bool:
    if raw is None:
        return fallback
    val = raw.strip().lower()
    if val in ("true", "yes", "sim", "on"):
        return True
    if val in ("false", "no", "nao", "não", "off"):
        return False
    return fallback


def get_tv_power_fast(ip: str, port: int, timeout: float) -> str | None:
    url = f"https://{ip}:{port}/api/v2/"
    ctx = ssl._create_unverified_context()
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            dev = (
                data.get("device") if isinstance(data.get("device"), dict) else data
            )
            raw = dev.get("PowerState") or data.get("PowerState")
            return raw.strip().lower() if isinstance(raw, str) else None
    except Exception:
        return None


def _connect_ws(tv_cfg: dict, timeout: float):
    from samsungtvws import SamsungTVWS

    return SamsungTVWS(
        host=tv_cfg.get("ip", "").strip(),
        port=int(str(tv_cfg.get("port", "8002")).strip() or "8002"),
        token=tv_cfg.get("token", "").strip() or None,
        timeout=timeout,
        name=tv_cfg.get("nome_app", "PCMS-Control").strip() or "PCMS-Control",
    )


def execute_power_action(tv_cfg: dict, is_idle: bool) -> bool:
    ip = tv_cfg.get("ip", "").strip()
    if not ip:
        return False

    port = int(str(tv_cfg.get("port", "8002")).strip() or "8002")
    timeout = max(0.2, float(str(tv_cfg.get("timeout_ws", "2.0")).replace(",", ".")))
    skip_standby = _is_true(tv_cfg.get("skip_if_standby"), True)
    skip_art = _is_true(tv_cfg.get("skip_if_art_on"), True)
    key = tv_cfg.get("key_power", "KEY_POWER").strip() or "KEY_POWER"

    if is_idle and skip_standby:
        p_state = get_tv_power_fast(ip, port, timeout)
        if p_state in ("standby", None):
            return False

    tv = _connect_ws(tv_cfg, timeout)
    try:
        if is_idle and skip_art:
            try:
                raw_art = tv.art().get_artmode()
                art_on = (
                    raw_art.strip().lower() == "on"
                    if isinstance(raw_art, str)
                    else bool(raw_art)
                )
                if art_on:
                    return False
            except Exception:
                return False

        tv.open()
        tv.send_key(key)
        time.sleep(0.1)
        return True
    except Exception:
        return False
    finally:
        try:
            tv.close()
        except Exception:
            pass


def pair_and_update_token(tv_cfg: dict, ini_path: Path) -> None:
    timeout = max(3.0, float(str(tv_cfg.get("timeout_ws", "2.0")).replace(",", ".")))
    tv = _connect_ws(tv_cfg, timeout)
    try:
        tv.open()
        new_token = getattr(tv, "token", None)
        if new_token and str(new_token).strip():
            _write_token_line(ini_path, str(new_token).strip())
    except Exception:
        pass
    finally:
        try:
            tv.close()
        except Exception:
            pass


def _write_token_line(ini_path: Path, new_token: str) -> None:
    if not ini_path.exists():
        return
    lines = ini_path.read_text(encoding="utf-8").splitlines(keepends=True)
    eol = "\r\n" if any(line.endswith("\r\n") for line in lines) else "\n"
    out = []
    in_tv = False
    updated = False
    tv_end_idx = None

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            if in_tv and not updated and tv_end_idx is None:
                tv_end_idx = len(out)
            in_tv = stripped.lower() == "[tv]"
            out.append(line)
            continue

        if in_tv and stripped.lower().startswith("token"):
            line_eol = (
                "\r\n"
                if line.endswith("\r\n")
                else ("\n" if line.endswith("\n") else eol)
            )
            out.append(f"token = {new_token}{line_eol}")
            updated = True
        else:
            out.append(line)

    if not updated:
        insert_at = tv_end_idx if tv_end_idx is not None else len(out)
        out.insert(insert_at, f"token = {new_token}{eol}")

    ini_path.write_text("".join(out), encoding="utf-8")