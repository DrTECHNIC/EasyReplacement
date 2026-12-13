from pathlib import Path
import subprocess
import sys

import build


def test_build_command(tmp_path, monkeypatch):
    project = tmp_path / 'project'
    project.mkdir()
    (project / 'public').mkdir()
    (project / 'public/icon.png').touch()
    monkeypatch.setattr(build, '__file__', str(project / 'build.py'))
    monkeypatch.chdir(tmp_path)
    calls = []

    def run(command, *, cwd, check):
        assert cwd == project
        assert check
        assert command[:3] == [sys.executable, '-m', 'PyInstaller']
        assert command[command.index('--add-data') + 1] == f"{project / 'public'}:public"
        assert command[command.index('--icon') + 1] == str(project / 'public/icon.png')
        assert command[command.index('--distpath') + 1] == str(project)
        assert command[-1] == str(project / 'main.py')
        temporary = Path(command[command.index('--specpath') + 1])
        assert temporary.is_dir()
        calls.append(temporary)

    monkeypatch.setattr(build.subprocess, 'run', run)
    assert build.main() == 0
    assert len(calls) == 1
    assert not calls[0].exists()


def test_build_failure(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(build, '__file__', str(tmp_path / 'build.py'))
    paths = []

    def run(command, *, cwd, check):
        assert '--add-data' not in command
        assert '--icon' not in command
        paths.append(Path(command[command.index('--specpath') + 1]))
        raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(build.subprocess, 'run', run)
    assert build.main() == 1
    assert 'Ошибка сборки' in capsys.readouterr().err
    assert not paths[0].exists()


def test_build_prefers_ico(tmp_path, monkeypatch):
    (tmp_path / 'public').mkdir()
    (tmp_path / 'public/icon.png').touch()
    (tmp_path / 'icon.ico').touch()
    monkeypatch.setattr(build, '__file__', str(tmp_path / 'build.py'))
    calls = []

    def run(command, *, cwd, check):
        assert command[command.index('--icon') + 1] == str(tmp_path / 'icon.ico')
        assert '--onefile' in command
        assert '--windowed' in command
        calls.append(command)

    monkeypatch.setattr(build.subprocess, 'run', run)
    assert build.main() == 0
    assert len(calls) == 1


def test_build_os_error(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(build, '__file__', str(tmp_path / 'build.py'))
    paths = []

    def run(command, *, cwd, check):
        paths.append(Path(command[command.index('--specpath') + 1]))
        raise OSError('cannot start Python')

    monkeypatch.setattr(build.subprocess, 'run', run)
    assert build.main() == 1
    assert 'cannot start Python' in capsys.readouterr().err
    assert not paths[0].exists()
