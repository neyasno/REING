"""Regression tests for the defects found in the legacy version (B7, B8).

Each test failed on the legacy code (tag `legacy-baseline`) and passes after the fix.
"""


# TD7: an invalid regular expression in --edit crashed with a traceback.
def test_td7_invalid_regex_in_edit_is_an_error_message(run):
    run("Write report")
    prefix = run()[1].split(" - ")[0]
    code, out, err = run("-e", prefix, "s/(/x/")
    assert (code, out) == (1, "")
    assert err.startswith('error: invalid pattern "(": ')
    assert run()[1].endswith("- Write report\n")  # task unchanged


# TD8: a directory with the name of the list crashed with a traceback.
def test_td8_directory_as_list_is_an_error_message(run, tmp_path):
    (tmp_path / "test").mkdir()
    code, out, err = run()
    assert (code, out) == (1, "")
    assert err.startswith("error: ") and err.endswith("is a directory, not a task file\n")


# TD9: metadata with ':' in a value, or '|' in hand-written text, crashed the parser.
def test_td9_colon_inside_metadata_value(run, tmp_path):
    (tmp_path / "test").write_text("Meeting | id:m1, at:10:30\n")
    assert run("-v")[1] == "m1 - Meeting\n"
    run("Another task")  # rewrite the file
    assert "Meeting | id:m1, at:10:30\n" in (tmp_path / "test").read_text()


def test_td9_pipe_in_hand_written_text(run, tmp_path):
    (tmp_path / "test").write_text("this | that\n")
    assert run()[1] == "4 - this | that\n"


# TD12: an unreadable task file crashed with a traceback.
def test_td12_unreadable_task_file_is_an_error_message(run, tmp_path, monkeypatch):
    (tmp_path / "test").write_text("Sample one.\n")

    def deny(*_args, **_kwargs):
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr("builtins.open", deny)
    code, out, err = run()
    assert (code, out) == (1, "")
    assert err.startswith("error: Permission denied - ")
