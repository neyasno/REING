"""Regression (characterization) tests of the t command line.

They describe the behaviour of the legacy version (tag `legacy-baseline`) and must
pass unchanged before and after the refactoring. Expected values come from running
the legacy program and from the original cram tests in this folder.
"""

SAMPLE_ONE_ID = "329950673481cb1c19102c982bfc63e745ab4a6f"
SAMPLE_TWO_ID = "7a4dc18c23f3b890602da09da1690ccfb4c87bd1"


# --- adding and listing -------------------------------------------------------

def test_empty_list_prints_nothing_and_creates_no_files(run, tmp_path):
    assert run() == (0, "", "")
    assert not list(tmp_path.iterdir())


def test_add_prints_shortest_unique_prefix(run):
    assert run("Sample", "one.") == (0, "3\n", "")
    assert run("Sample two.") == (0, "7\n", "")
    assert run("this | that") == (0, "4\n", "")


def test_list_is_sorted_by_id(run):
    run("Sample two.")
    run("Sample one.")
    run("this | that")
    assert run()[1] == "3 - Sample one.\n4 - this | that\n7 - Sample two.\n"


def test_add_verbose_prints_full_id_and_quiet_prints_nothing(run):
    assert run("-v", "bar")[1] == "62cdb7020ff920e5aa642c3d4066950dd1f01f4d\n"
    assert run("-q", "baz")[1] == ""


def test_list_verbose_and_quiet(run):
    run("Sample one.")
    assert run("-v")[1] == f"{SAMPLE_ONE_ID} - Sample one.\n"
    assert run("-q")[1] == "Sample one.\n"


def test_prefixes_are_padded_to_the_same_width(run):
    for text in ["Sample one.", "Sample two.", "1", "2", "3", "4", "5", "6"]:
        run(text)
    lines = run()[1].splitlines()
    assert len({line.index(" - ") for line in lines}) == 1


def test_grep_filters_case_insensitively(run):
    run("Buy milk")
    run("Write report")
    assert run("-g", "MILK")[1].endswith("- Buy milk\n")
    assert len(run("--grep", "milk")[1].splitlines()) == 1


def test_options_and_text_can_be_mixed(run):
    assert run("Sample", "-q", "one.") == (0, "", "")
    assert run("-q")[1] == "Sample one.\n"


# --- task file format ---------------------------------------------------------

def test_task_file_format(run, tmp_path):
    run("Sample one.")
    run("Sample two.")
    content = (tmp_path / "test").read_text()
    assert content == (
        f"Sample one. | id:{SAMPLE_ONE_ID}\n"
        f"Sample two. | id:{SAMPLE_TWO_ID}\n"
    )
    assert (tmp_path / ".test.done").read_text() == ""


def test_manually_written_file_without_ids(run, tmp_path):
    (tmp_path / "test").write_text("Sample one.\nSample two.\n")
    assert run()[1] == "3 - Sample one.\n7 - Sample two.\n"


def test_custom_ids_and_comments_in_file(run, tmp_path):
    (tmp_path / "test").write_text(
        "# a comment\n"
        "Custom one. | id: custom1\n"
        "Custom two. | id: custom2\n"
    )
    assert run()[1] == "custom1 - Custom one.\ncustom2 - Custom two.\n"


def test_legacy_file_keeps_its_ids(run, tmp_path):
    """A file written by the legacy version is read with the same IDs."""
    (tmp_path / "test").write_text(f"Sample one. | id:{SAMPLE_ONE_ID}\n")
    assert run("-v")[1] == f"{SAMPLE_ONE_ID} - Sample one.\n"


def test_separate_task_directories(run, tmp_path):
    beer, books = tmp_path / "beer", tmp_path / "books"
    beer.mkdir()
    books.mkdir()
    assert run("Dogfish Head 120 minute IPA", task_dir=beer)[1] == "7\n"
    assert run("Your Inner Fish", task_dir=books)[1] == "0\n"
    assert run(task_dir=beer)[1] == "7 - Dogfish Head 120 minute IPA\n"
    assert run("-f", "0", task_dir=beer)[0] == 1


def test_separate_lists_in_one_directory(run):
    run("Work task", list_name="work")
    assert run()[1] == ""
    assert run(list_name="work")[1].endswith("- Work task\n")


# --- finishing, removing, editing ---------------------------------------------

def test_finish_moves_task_to_done_file(run, tmp_path):
    run("Sample one.")
    run("Sample two.")
    assert run("-f", "7") == (0, "", "")
    assert run()[1] == "3 - Sample one.\n"
    assert run("--done")[1] == "7 - Sample two.\n"
    assert (tmp_path / ".test.done").read_text() == f"Sample two. | id:{SAMPLE_TWO_ID}\n"


def test_finish_with_delete_if_empty_removes_file(run, tmp_path):
    run("Sample.")
    run("--delete-if-empty", "-f", "a")
    assert not (tmp_path / "test").exists()
    assert (tmp_path / ".test.done").exists()


def test_remove_deletes_task_without_marking_done(run):
    run("Sample one.")
    assert run("-r", "3") == (0, "", "")
    assert run()[1] == ""
    assert run("--done")[1] == ""


def test_edit_replaces_text_and_id(run):
    run("Sample.")
    assert run("-e", "a", "New", "sample.") == (0, "", "")
    assert run()[1] == "d - New sample.\n"


def test_edit_with_substitution(run):
    run("Buy milk")
    prefix = run()[1].split(" - ")[0]
    assert run("-e", prefix, "s/milk/bread/") == (0, "", "")
    assert run()[1].endswith("- Buy bread\n")
    prefix = run()[1].split(" - ")[0]
    assert run("-e", prefix, "/bread/cheese/")[0] == 0
    assert run()[1].endswith("- Buy cheese\n")


# --- errors -------------------------------------------------------------------

def test_unknown_prefix(run):
    run("Sample one.")
    assert run("-f", "BAD") == (1, "", 'error: the ID "BAD" does not match any task\n')
    assert run("-e", "BAD", "text")[0] == 1
    assert run("-r", "BAD")[0] == 1


def test_ambiguous_prefix(run):
    for text in ["1", "4", "11"]:  # IDs 356a..., 1b64..., 17ba...
        run(text)
    assert run("-f", "1") == (1, "", 'error: the ID "1" matches more than one task\n')


def test_full_id_is_accepted_even_if_it_prefixes_another(run, tmp_path):
    (tmp_path / "test").write_text("A | id:ab\nB | id:abc\n")
    assert run("-f", "ab") == (0, "", "")
    assert run("-v")[1] == "abc - B\n"


def test_newline_in_text_is_rejected(run):
    assert run("two\nlines") == (1, "", "error: task text cannot contain newlines\n")

