import sys
from datetime import datetime

import pytest

from termgraph import termgraph as tg


def test_init_args(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["termgraph", "input.dat"])
    args = tg.init_args()
    assert args["filename"] == "input.dat"
    assert args["width"] == 50
    assert args["scale"] is None


@pytest.mark.parametrize(
    "rows,options",
    [
        (1, ["--width", "10"]),
        (300, ["--width", "1000"]),
        (1, ["--version"]),
        (1, ["--help"]),
    ],
)
def test_cli_closed_stdout_pipe(tmp_path, rows, options):
    """Exercise interpreter shutdown too, not only errors raised inside draw."""
    import os
    import subprocess
    import sys

    # One small row fails at the final flush; many wide rows fail while drawing.
    data_file = tmp_path / f"pipe-{rows}.dat"
    data_file.write_text("item 1\n" * rows)
    read_fd, write_fd = os.pipe()
    os.close(read_fd)
    try:
        result = subprocess.run(
            [sys.executable, "-m", "termgraph.termgraph", str(data_file), *options],
            check=False,
            stdout=write_fd,
            stderr=subprocess.PIPE,
            text=True,
            timeout=15,
        )
    finally:
        os.close(write_fd)
    assert result.returncode == 1
    assert result.stderr == ""


@pytest.mark.parametrize(
    "today",
    [
        "2026-12-24",
        "2026-12-28",  # one year earlier is a Sunday
        "2028-02-29",  # no such day one year earlier
    ],
)
def test_calendar_without_start_date_shows_today(monkeypatch, capsys, today):
    class FakeDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls.fromisoformat(today)

    monkeypatch.setattr(tg, "datetime", FakeDatetime)

    tg.calendar_heatmap(
        [[1.0]], [today], {"color": None, "custom_tick": "X", "start_dt": None}
    )

    assert "X" in capsys.readouterr().out
