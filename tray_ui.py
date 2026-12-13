import os
from pathlib import Path
import threading


def start_tray(
    ini_path: Path, base_dir: Path, get_cfg_fn, worker_fn, stop_event
) -> None:
  from PIL import Image, ImageDraw
  import pystray

  cfg = get_cfg_fn()
  tray_sec = cfg["TRAY"] if "TRAY" in cfg else {}
  app_name = tray_sec.get("name", "mocio").strip() or "mocio"
  icon_raw = tray_sec.get("icon_path", "mocio.ico").strip()

  icon_img = None
  if icon_raw:
    p = Path(icon_raw) if Path(icon_raw).is_absolute() else (base_dir / icon_raw)
    if p.exists():
      try:
        with Image.open(p) as im:
          icon_img = im.convert("RGBA").copy()
      except Exception:
        pass

  if icon_img is None:
    icon_img = Image.new("RGBA", (64, 64), (30, 30, 30, 255))
    ImageDraw.Draw(icon_img).ellipse((12, 12, 52, 52), fill=(52, 152, 219, 255))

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
      pystray.MenuItem("Editar ini", _edit_ini),
      pystray.MenuItem("Gerar token", _gen_token),
      pystray.Menu.SEPARATOR,
      pystray.MenuItem("Sair", _quit),
  )

  icon = pystray.Icon(app_name, icon_img, app_name, menu=menu)
  worker = threading.Thread(target=worker_fn, args=(icon,), name="mocio-worker", daemon=True)

  def _setup(active_icon):
    active_icon.visible = True
    worker.start()

  icon.run(setup=_setup)
  worker.join(timeout=4.0)