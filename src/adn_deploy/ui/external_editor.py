"""Launch a terminal editor without corrupting the Textual TUI."""

from __future__ import annotations

import os
import shlex
import shutil
import subprocess
from pathlib import Path

from textual.app import App

# Inside the Docker CLI container the host's /opt/adn-docker is mounted at these paths.
_CONTAINER_TO_HOST = (("/compose/", "/opt/adn-docker/"), ("/server-root/", "/opt/adn-docker/"))


def host_path(path: Path) -> str:
    """The path as the sysop sees it on the host (Docker CLI container paths mapped back)."""
    text = str(path)
    if os.environ.get("ADN_DEPLOY_DOCKER", "") in ("1", "true", "yes"):
        for inside, outside in _CONTAINER_TO_HOST:
            if text.startswith(inside):
                return outside + text[len(inside):]
    return text


def find_editor() -> list[str] | None:
    """$EDITOR when it exists, else nano, else vi."""
    choices = [os.environ.get("EDITOR", "").strip(), "nano", "vi"]
    for choice in filter(None, choices):
        argv = shlex.split(choice)
        if argv and shutil.which(argv[0]):
            return argv
    return None


def run_external_editor(app: App, path: Path) -> int:
    """Suspend the TUI, run the editor on ``path``, then restore the screen."""
    editor = find_editor()
    if editor is None:
        from adn_deploy.ui.widgets import OutputScreen

        app.push_screen(
            OutputScreen(
                "No editor available",
                "No terminal editor (nano, vi) was found.\n\n"
                f"Edit the file from the host instead:\n  sudo nano {host_path(path)}",
            )
        )
        return 127
    with app.suspend():
        return subprocess.run([*editor, str(path)], check=False).returncode
