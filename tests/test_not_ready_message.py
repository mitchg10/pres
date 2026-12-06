from pathlib import Path

from presentation_maker.screenshot import _not_ready_message


def test_hidden_dir_names_the_cause():
    msg = _not_ready_message("file:///x", Path("/Users/me/.claude/jobs/1/tmp/m/presentations/d"))
    assert "hidden directory" in msg
    assert "/tmp" in msg


def test_plain_path_keeps_index_files_hint():
    msg = _not_ready_message("file:///x", Path("/tmp/m/presentations/d"))
    assert "hidden directory" not in msg
    assert "index_files/" in msg
