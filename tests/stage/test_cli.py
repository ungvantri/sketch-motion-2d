"""Kiểm tra chế độ khởi chạy, tham số dòng lệnh và thư mục xuất ảnh."""

import subprocess
import sys

import pytest

import main
from src.character.image_io import load_image
from src.paths import PROJECT_ROOT


def test_headless_entry_point_does_not_import_pygame_or_tools(tmp_path):
    script = """
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).parent))
sys.modules['pygame'] = None
sys.modules['tools'] = None
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
"""
    subprocess.run(
        [
            sys.executable,
            "-B",
            "-c",
            script,
            str(PROJECT_ROOT / "main.py"),
            "--sample",
            "--auto",
            "1",
            "--mode",
            "preview",
            "--save",
            "frames",
        ],
        cwd=tmp_path,
        check=True,
        timeout=60,
        capture_output=True,
    )
    assert load_image(tmp_path / "frames" / "preview_0000.png").shape == (600, 800, 3)


def test_interactive_mode_respects_flag(monkeypatch):
    seen = []
    monkeypatch.setattr("src.stage.playback.run_app", lambda app, *a, **kw: seen.append(app.mode))
    main.main(["--sample", "--mode", "obstacle"])
    assert seen == ["obstacle"]


def test_auto_export_uses_paths_outside_launch_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    main.main(["--sample", "--auto", "2", "--export", "dữ liệu", "--save", "ảnh"])
    assert load_image("dữ liệu/character_rgba.png").shape == (500, 400, 4)
    assert load_image("ảnh/whack_0000.png").shape == (600, 800, 3)


@pytest.mark.parametrize("arg", ["0", "-1"])
def test_auto_invalid_count_exits_with_usage(arg):
    with pytest.raises(SystemExit) as err:
        main.main(["--sample", "--auto", arg])
    assert err.value.code == 2
