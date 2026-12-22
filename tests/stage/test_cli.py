"""Kiểm tra chế độ khởi chạy, tham số dòng lệnh và thư mục xuất ảnh."""

import os
import subprocess
import sys

import pytest

import main
from src.character.image_io import load_image
from src.paths import PROJECT_ROOT


def test_unreadable_extra_motion_does_not_disable_other_modes(tmp_path, monkeypatch, capsys):
    path = tmp_path / "bad.json"
    path.write_text('{"fps":0,"frames":[]}', encoding="utf-8")
    monkeypatch.setattr(main, "MOTION", path)
    args = ["--sample", "--auto", "1", "--save", str(tmp_path)]
    main.main([*args, "--preset", "dance"])
    assert (tmp_path / "preview_0000.png").exists()
    with pytest.raises(SystemExit) as error:
        main.main([*args, "--preset", "file"])
    assert error.value.code == 2 and "bad.json" in capsys.readouterr().err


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


def test_redirected_output_preserves_vietnamese_on_legacy_windows_encoding(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-B",
            str(PROJECT_ROOT / "main.py"),
            "--sample",
            "--auto",
            "1",
            "--mode",
            "preview",
            "--save",
            str(tmp_path),
        ],
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
        check=True,
        capture_output=True,
        timeout=60,
    )
    assert "ảnh:" in result.stdout.decode("utf-8")


def test_silent_export_of_saved_background_on_windows(tmp_path):
    import numpy as np

    from src.character.project import open_character
    from src.character.storage import save_character
    from src.rendering.scenery import CustomBackground

    color = (132, 173, 128)
    scene = CustomBackground(np.full((600, 800, 3), color, np.uint8))
    path = save_character(open_character(), scene, tmp_path / "phông riêng")
    subprocess.run(
        [
            sys.executable,
            "-B",
            str(PROJECT_ROOT / "main.py"),
            "--image",
            str(path),
            "--mode",
            "preview",
            "--auto",
            "1",
            "--save",
            str(tmp_path),
        ],
        env={**os.environ, "PYTHONIOENCODING": "cp1252"},
        stdout=subprocess.DEVNULL,
        check=True,
        timeout=60,
    )
    assert tuple(load_image(tmp_path / "preview_0000.png")[0, 0]) == color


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


def test_auto_uses_saved_joints_without_running_detection(tmp_path, monkeypatch):
    import json

    from src.character.project import Project, open_character
    from src.character.storage import save_character

    project = open_character()
    project.joints["wrist_r"] = (362, 215)
    path = save_character(project, "sunset", tmp_path)
    monkeypatch.setattr(Project, "detect", lambda self: pytest.fail("Đã lưu đủ khớp"))
    main.main(
        [
            "--image",
            str(path),
            "--mode",
            "preview",
            "--auto",
            "1",
            "--save",
            str(tmp_path),
            "--export",
            str(tmp_path),
        ]
    )
    joints = json.loads((tmp_path / "character_joints.json").read_text(encoding="utf8"))
    assert joints["wrist_r"] == [362, 215]
    assert load_image(tmp_path / "preview_0000.png").shape == (600, 800, 3)
