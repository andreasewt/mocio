import os
from pathlib import Path
import threading


def _load_icon(icon_path: Path):
    if icon_path.exists():
        from PIL import Image

        return Image.open(icon_path)
    return None


def start_tray(
    ini_path: Path, base_dir: Path, get_cfg_fn, worker_fn, stop_event
) -> None:
    import pystray

    cfg = get_cfg_fn()
    tray_sec = cfg["TRAY"] if "TRAY" in cfg else {}
    app_name = tray_sec.get("name", "mocio").strip() or "mocio"
    icon_raw = tray_sec.get("icon_path", "mocio.ico").strip()

    icon_path = (
        Path(icon_raw)
        if icon_raw and Path(icon_raw).is_absolute()
        else (base_dir / (icon_raw or "mocio.ico"))
    )
    icon_img = _load_icon(icon_path)

    def _edit_ini(icon, item):
        if ini_path.exists():
            os.startfile(str(ini_path))

    def _gen_token(icon, item):
        def _task():
            import tv_ctrl

            c = get_cfg_fn()
            if "TV" in c:
                tv_ctrl.pair_and_update_token(dict(c["TV"]), ini_path)

        threading.Thread(target=_task, name="mocio-token", daemon=True).start()

    def _quit(icon, item):
        stop_event.set()
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem("Edit ini", _edit_ini),
        pystray.MenuItem("Get token", _gen_token),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Exit", _quit),
    )

    icon = pystray.Icon(app_name, icon_img, app_name, menu=menu)
    worker = threading.Thread(
        target=worker_fn, args=(icon,), name="mocio-worker", daemon=True
    )

    def _setup(active_icon):
        active_icon.visible = True
        worker.start()

    try:
        icon.run(setup=_setup)
    finally:
        worker.join(timeout=4.0)
        if hasattr(icon_img, "close"):
            try:
                icon_img.close()
            except Exception:
                pass