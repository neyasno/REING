"""Unit tests of the t_core modules (added with the split into modules, B4)."""

import pytest

from t_core import storage
from t_core.errors import InvalidTaskfile
from t_core.tasks import TaskDict, _prefixes


def test_prefixes_are_shortest_unique():
    assert _prefixes(["abc", "abd", "x"]) == {"abc": "abc", "abd": "abd", "x": "x"}
    assert _prefixes(["1b64", "17ba", "356a"]) == {"1b64": "1b", "17ba": "17", "356a": "3"}


def test_prefix_of_id_that_is_part_of_another_id():
    assert _prefixes(["ab", "abc"]) == {"ab": "ab", "abc": "abc"}


def test_taskline_round_trip():
    task = storage.task_from_taskline("Buy milk | id:42, due:today")
    assert task == {"text": "Buy milk", "id": "42", "due": "today"}
    assert storage.tasklines_from_tasks([task]) == ["Buy milk | id:42, due:today\n"]


def test_taskline_without_meta_gets_hash_id():
    task = storage.task_from_taskline("Sample one.")
    assert task == {"id": storage.task_id("Sample one."), "text": "Sample one."}


def test_comment_line_is_ignored():
    assert storage.task_from_taskline("  # comment") is None


def test_directory_as_task_file_is_rejected(tmp_path):
    (tmp_path / "work").mkdir()
    with pytest.raises(InvalidTaskfile):
        storage.task_file_paths(str(tmp_path), "work")


def test_taskdict_reads_and_writes(tmp_path):
    tasks = TaskDict(taskdir=str(tmp_path), name="test")
    tasks.add_task("Sample one.", verbose=False, quiet=True)
    tasks.write()
    again = TaskDict(taskdir=str(tmp_path), name="test")
    assert [t["text"] for t in again.tasks.values()] == ["Sample one."]
    assert not again.done
