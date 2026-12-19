"""Expose the bundled xps-plex commands over MCP."""

from pathlib import Path
import subprocess

from mcp.server.mcpserver import MCPServer


mcp = MCPServer("xps-plex")
SCRIPT = Path(__file__).resolve().parents[2] / "skills/xps-plex/scripts/xps-plex.sh"


def _run(*args: str) -> str:
    try:
        result = subprocess.run(
            ["bash", str(SCRIPT), *args], capture_output=True, text=True, timeout=180
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError("Timed out waiting for XPS. Check status before retrying.") from None
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or "XPS command failed")
    return result.stdout.strip()


@mcp.tool()
def xps_status() -> str:
    """Report proxy availability, browser counts and window titles."""
    return _run("status")


@mcp.tool()
def xps_start_proxy() -> str:
    """Start v2rayN if needed and park its window."""
    return _run("start-proxy")


@mcp.tool()
def open_page(browser: str = "firefox", fullscreen: bool = True) -> str:
    """Open the configured page. Fullscreen applies to the browser window."""
    if browser not in ("firefox", "brave"):
        raise ValueError("Use firefox or brave")
    return _run("open", "--browser", browser, *([] if fullscreen else ["--windowed"]))


@mcp.tool()
def change_channel(channel: str) -> str:
    """Request a Plex channel in dedicated Firefox. Accept a channel slug or alias."""
    return _run("change-channel", channel)


@mcp.tool()
def playback_status() -> str:
    """Sample Firefox media, audio and visible frame changes. Report uncertain states."""
    return _run("playback-status")


@mcp.tool()
def player_fullscreen() -> str:
    """Send Plex's F toggle once. Use only when the guide is visible."""
    return _run("player-fullscreen")


@mcp.tool()
def unmute() -> str:
    """Send M once for a confirmed crossed-out Plex speaker. Never change system volume."""
    return _run("unmute")


if __name__ == "__main__":
    mcp.run()
