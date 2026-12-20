"""Kiểm tra chế độ khởi chạy, tham số dòng lệnh và thư mục xuất ảnh."""

import pytest

import main
from src.preprocessing.image_input import load_image


def test_interactive_mode_respects_flag(monkeypatch):
    seen = []
    monkeypatch.setattr(main, "run_app", lambda app, *a, **kw: seen.append(app.mode))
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
