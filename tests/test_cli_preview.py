"""Preview selection, history, and Tab-completion, driven through the real CLI."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from presentation_maker import cli, generator, recent, selection

runner = CliRunner()


@pytest.fixture
def project(tmp_path: Path, monkeypatch) -> Path:
    for entry in ("presentations/solo", "presentations/talks/keynote", "posters/board"):
        (tmp_path / entry).mkdir(parents=True)
        (tmp_path / entry / "index.qmd").write_text('---\ntitle: "It\'s $HOME"\n---\n')
    monkeypatch.setattr(generator, "project_root", lambda: tmp_path)
    return tmp_path


@pytest.fixture
def launched(monkeypatch) -> list[list[str]]:
    calls: list[list[str]] = []

    def _run(cmd, **_kwargs):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(cli.subprocess, "run", _run)
    return calls


def test_previews_a_foldered_deck_by_slug(project: Path, launched) -> None:
    assert runner.invoke(cli.app, ["preview", "keynote"]).exit_code == 0
    assert launched == [["quarto", "preview", str(project / "presentations/talks/keynote/index.qmd")]]


def test_preview_accepts_a_poster(project: Path, launched) -> None:
    assert runner.invoke(cli.app, ["preview", "board"]).exit_code == 0
    assert recent.load(project) == (("poster", "board"),)


def test_recent_reopens_the_last_one_even_after_a_move(project: Path, launched) -> None:
    runner.invoke(cli.app, ["preview", "solo"])
    assert runner.invoke(cli.app, ["move", "solo", "talks"]).exit_code == 0
    assert runner.invoke(cli.app, ["preview", "--recent"]).exit_code == 0
    assert launched[-1][-1] == str(project / "presentations/talks/solo/index.qmd")


def test_poster_recent_skips_presentations(project: Path, launched) -> None:
    runner.invoke(cli.app, ["preview", "board"])
    runner.invoke(cli.app, ["preview", "solo"])
    assert runner.invoke(cli.app, ["poster", "preview", "-r"]).exit_code == 0
    assert launched[-1][-1] == str(project / "posters/board/index.qmd")


def test_recent_skips_a_deleted_deck(project: Path, launched) -> None:
    recent.record(project, "presentation", "solo")
    recent.record(project, "presentation", "gone")
    assert runner.invoke(cli.app, ["preview", "-r"]).exit_code == 0
    assert "solo" in launched[-1][-1]


@pytest.mark.parametrize("args", [["-r"], ["solo", "-r"], ["nope"], []])
def test_unusable_requests_exit_without_launching(project: Path, launched, args) -> None:
    """The last case is no name without a terminal: it must list names, not hang."""
    result = runner.invoke(cli.app, ["preview", *args])
    assert result.exit_code == 1
    assert launched == []
    if not args:
        assert "talks/keynote" in result.output


def test_closing_a_preview_makes_it_the_most_recent(project: Path, monkeypatch) -> None:
    def _interrupted(_cmd, **_kwargs):
        recent.record(project, "poster", "board")  # another preview opened meanwhile
        raise KeyboardInterrupt

    monkeypatch.setattr(cli.subprocess, "run", _interrupted)
    runner.invoke(cli.app, ["preview", "solo"])
    assert recent.load(project)[0] == ("presentation", "solo")


@pytest.mark.parametrize(
    ("typed", "expected"),
    [
        ("", ["solo", "keynote", "board"]),
        ("key", ["keynote"]),
        ("tal", ["talks/keynote"]),
        ("talks/", ["talks/keynote"]),
        ("zzz", []),
    ],
)
def test_completion_candidates(project: Path, typed: str, expected: list[str]) -> None:
    found = selection.completer(*selection.ANY)(typed)
    assert [value for value, _ in found] == expected
    assert all(help_text for _, help_text in found), "PowerShell rejects a blank tooltip"


def test_completion_outside_a_project_is_silent(monkeypatch) -> None:
    def _no_root() -> Path:
        raise RuntimeError("no project")

    monkeypatch.setattr(generator, "project_root", _no_root)
    assert selection.completer(*selection.ANY)("") == []
    assert selection.complete_folder("") == []


@pytest.mark.parametrize(
    ("shell", "env"),
    [
        ("zsh", {"_TYPER_COMPLETE_ARGS": "pres preview key"}),
        ("bash", {"COMP_WORDS": "pres preview key", "COMP_CWORD": "2"}),
        (
            "powershell",
            {
                "_TYPER_COMPLETE_ARGS": "pres preview key",
                "_TYPER_COMPLETE_WORD_TO_COMPLETE": "key",
            },
        ),
    ],
)
def test_each_shell_gets_the_slug(project: Path, shell: str, env: dict[str, str]) -> None:
    result = runner.invoke(
        cli.app, [], prog_name="pres", env={"_PRES_COMPLETE": f"complete_{shell}", **env}
    )
    assert "keynote" in result.output
    assert "$HOME" not in result.output, "deck titles must not reach the shell's eval"
