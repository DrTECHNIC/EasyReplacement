import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def build_executable():
    """Собирает приложение для текущей ОС в каталоге проекта."""
    project = Path(__file__).resolve().parent
    with TemporaryDirectory(prefix="easyreplacement-") as temporary:
        command = [
            sys.executable, "-m", "PyInstaller", "--onefile", "--windowed",
            "--name", "cipher_tool", "--distpath", str(project),
            "--workpath", str(Path(temporary) / "work"),
            "--specpath", temporary,
        ]
        if (project / "public").is_dir():
            command.extend(["--add-data", f"{project / 'public'}:public"])
        if (project / "icon.ico").is_file():
            command.extend(["--icon", str(project / "icon.ico")])
        elif (project / "public/icon.png").is_file():
            command.extend(["--icon", str(project / "public/icon.png")])
        command.append(str(project / "main.py"))
        subprocess.run(command, cwd=project, check=True)


def main():
    try:
        build_executable()
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Ошибка сборки: {error}. Проверьте установку PyInstaller и Pillow.", file=sys.stderr)
        return 1
    print("Сборка завершена успешно.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
