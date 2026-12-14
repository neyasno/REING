"""Shared fixtures: run the t command line in-process on a temporary task directory."""

import sys

import pytest

import t


@pytest.fixture
def run(tmp_path, monkeypatch, capsys):
    """Return a function that runs `t --task-dir <tmp> --list test <args>`.

    The function returns (exit_code, stdout, stderr).
    """
    def _run(*args, list_name="test", task_dir=None):
        directory = task_dir if task_dir is not None else tmp_path
        argv = ["t", "--task-dir", str(directory), "--list", list_name, *args]
        monkeypatch.setattr(sys, "argv", argv)
        code = 0
        try:
            t._main()  # pylint: disable=protected-access
        except SystemExit as exc:
            code = exc.code
        out, err = capsys.readouterr()
        return code, out, err

    return _run
