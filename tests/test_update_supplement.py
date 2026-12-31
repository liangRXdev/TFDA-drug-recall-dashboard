"""update_supplement.py 的 --once-per-day 判斷（不連網、不碰 git）。"""
import pytest

import update_supplement as wrap


# ----------------------------------------------------------------------
# --once-per-day：解鎖觸發每次解鎖都會動，今天成功過就不再抓
# ----------------------------------------------------------------------
@pytest.fixture
def stamp(tmp_path, monkeypatch):
    path = tmp_path / "last_success"
    monkeypatch.setattr(wrap, "STAMP_PATH", str(path))
    return path


def run_cli(code=0, argv=("--once-per-day",), today="2026-12-31"):
    """回傳 (exit 碼, 是否真的執行了作業)。"""
    ran = []

    def job():
        ran.append(True)
        return code
    return wrap.cli(list(argv), job=job, logger=lambda _m: None, today=today), bool(ran)


def test_second_run_same_day_is_skipped_and_next_day_runs(stamp):
    assert run_cli() == (0, True)
    assert run_cli() == (0, False)
    assert run_cli(today="2027-01-01") == (0, True)


@pytest.mark.parametrize("code", [1, 2, 3])
def test_unsuccessful_run_is_retried(stamp, code):
    assert run_cli(code) == (code, True)
    assert not stamp.exists()
    assert run_cli() == (0, True)


def test_manual_run_without_flag_is_never_skipped(stamp):
    run_cli()
    assert run_cli(argv=()) == (0, True)


@pytest.mark.parametrize("content", [b"", b"garbage", b"\xff\xfe"])
def test_unreadable_stamp_runs(stamp, content):
    stamp.write_bytes(content)
    assert run_cli() == (0, True)


def test_stamp_write_failure_does_not_fail_the_run(tmp_path, monkeypatch):
    monkeypatch.setattr(wrap, "STAMP_PATH", str(tmp_path / "missing" / "last_success"))
    assert run_cli() == (0, True)
