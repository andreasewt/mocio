from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess
import sys


DEFAULT_HIDDEN_IMPORTS = [
    "tv_ctrl",
    "tray_ui",
    "dont_sleep",
    "logger_util",
    "pystray",
    "PIL",
    "samsungtvws",
]

DEFAULT_EXCLUDED_MODULES = [
    "tkinter",
    "unittest",
    "pydoc",
    "sqlite3",
]


def _resolve_venv_python(project_root: Path) -> str:
    if sys.platform == "win32":
        venv_python = project_root / ".venv" / "Scripts" / "python.exe"
    else:
        venv_python = project_root / ".venv" / "bin" / "python"

    if venv_python.exists():
        return str(venv_python)
    return sys.executable


def build_pyinstaller_command(
    project_root: Path,
    python_exe: str,
    entry_script: str = "mocio.py",
    name: str = "mocio",
    icon_path: str = "mocio.ico",
    mode: str = "onefile",
    console: bool = False,
    clean: bool = True,
    hidden_imports: list[str] | None = None,
    exclude_modules: list[str] | None = None,
) -> list[str]:
    cmd = [python_exe, "-m", "PyInstaller"]

    if mode == "onedir":
        cmd.append("--onedir")
    else:
        cmd.append("--onefile")

    if not console:
        cmd.append("--noconsole")

    if clean:
        cmd.append("--clean")

    icon_file = project_root / icon_path
    if icon_path and icon_file.exists():
        cmd.extend(["--icon", str(icon_file)])
    elif icon_path:
        cmd.extend(["--icon", icon_path])

    cmd.extend(["--name", name])

    for mod in hidden_imports if hidden_imports is not None else DEFAULT_HIDDEN_IMPORTS:
        if mod.strip():
            cmd.extend(["--hidden-import", mod.strip()])

    for mod in exclude_modules if exclude_modules is not None else DEFAULT_EXCLUDED_MODULES:
        if mod.strip():
            cmd.extend(["--exclude-module", mod.strip()])

    cmd.append(str(project_root / entry_script))
    return cmd


def clean_build_artifacts(project_root: Path) -> None:
    for folder_name in ("build", "dist", "__pycache__"):
        target = project_root / folder_name
        if target.exists():
            shutil.rmtree(target, ignore_errors=True)

    for spec_file in project_root.glob("*.spec"):
        try:
            spec_file.unlink()
        except OSError:
            pass


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compila o executável do mocio usando PyInstaller com a configuração padrão do projeto."
    )
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parent),
        help="Pasta raiz do projeto (padrão: pasta onde está o compiler.py).",
    )
    parser.add_argument(
        "--entry",
        default="mocio.py",
        help="Script principal de entrada (padrão: mocio.py).",
    )
    parser.add_argument(
        "--name",
        default="mocio",
        help="Nome do executável gerado (padrão: mocio).",
    )
    parser.add_argument(
        "--icon",
        default="mocio.ico",
        help="Caminho do ícone .ico (padrão: mocio.ico).",
    )
    parser.add_argument(
        "--onedir",
        action="store_true",
        help="Gera em pasta (dist/<nome>/<nome>.exe) em vez de executável único (--onefile).",
    )
    parser.add_argument(
        "--console",
        action="store_true",
        help="Mantém janela de console aberta (padrão: --noconsole).",
    )
    parser.add_argument(
        "--no-clean",
        action="store_true",
        help="Não passa --clean ao PyInstaller.",
    )
    parser.add_argument(
        "--clean-only",
        action="store_true",
        help="Remove build/, dist/, __pycache__/ e arquivos .spec sem compilar.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Apenas exibe o comando que seria executado.",
    )
    parser.add_argument(
        "--system-python",
        action="store_true",
        help="Usa o interpretador Python atual em vez de priorizar .venv.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    project_root = Path(args.root).resolve()

    if args.clean_only:
        clean_build_artifacts(project_root)
        print(f"Artefatos de build removidos em: {project_root}")
        return 0

    entry_path = project_root / args.entry
    if not entry_path.exists():
        print(f"Erro: arquivo de entrada não encontrado: {entry_path}", file=sys.stderr)
        return 1

    python_exe = (
        sys.executable
        if args.system_python
        else _resolve_venv_python(project_root)
    )
    mode = "onedir" if args.onedir else "onefile"

    cmd = build_pyinstaller_command(
        project_root=project_root,
        python_exe=python_exe,
        entry_script=args.entry,
        name=args.name,
        icon_path=args.icon,
        mode=mode,
        console=args.console,
        clean=not args.no_clean,
    )

    print("Executando comando:")
    print(" ".join(subprocess.list2cmdline([part]) for part in cmd))

    if args.dry_run:
        return 0

    completed = subprocess.run(cmd, cwd=str(project_root))
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
