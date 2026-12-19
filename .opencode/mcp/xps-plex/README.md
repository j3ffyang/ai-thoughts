# xps-plex MCP

This local MCP server controls a remote Hyprland desktop through SSH. It calls the [shared launcher](../../skills/xps-plex/scripts/xps-plex.sh). Keep both directories in their repository layout.

## Tools

| Tool | Result |
|---|---|
| `xps_status()` | Proxy listener, process counts and window titles |
| `xps_start_proxy()` | v2rayN startup and workspace placement |
| `open_page(browser="firefox", fullscreen=True)` | Configured page in Firefox or Brave |
| `change_channel(channel)` | Firefox navigation and playback sample for a Plex slug or alias |
| `playback_status()` | Media channel, playback estimate, window state and audio evidence |
| `player_fullscreen()` | One Plex `f` toggle for a visible guide |
| `unmute()` | One Plex `m` toggle for a crossed-out speaker with no Firefox stream |

Use `change_channel("reuters")` to request Reuters. Check `requested` against `media channel`. A background tab can supply the media metadata. Browser fullscreen and player fullscreen are independent. Never repeat a toggle without checking its effect.

See the [operator guide](../../skills/xps-plex/SKILL.md) for aliases, environment variables, playback checks and recovery.

## Requirements

Install `uv`, Bash and OpenSSH locally. Configure a trusted SSH alias with key authentication. Verify the host key before use.

| Remote component | Purpose |
|---|---|
| Bash, Hyprland, `hyprctl`, `jq`, `ss`, `pgrep` | Session discovery and window control |
| Firefox or Brave | Page launch |
| v2rayN and XWayland | Optional proxy startup |
| Python 3, Firefox, `playerctl`, `pactl`, `grim` | Playback checks |
| Hyprland with `hl.dsp.send_shortcut` | Player controls |

## Register the server

Add this entry to `opencode.jsonc`. Adjust the absolute path. Restart the MCP client after changes.

```jsonc
"mcp": {
  "xps-plex": {
    "type": "local",
    "command": [
      "uv", "run", "--with", "mcp",
      "/path/to/.opencode/mcp/xps-plex/server.py"
    ],
    "environment": {
      "XPS_SSH_HOST": "xps",
      "XPS_V2RAY_DIR": "/opt/v2rayN-linux-64"
    },
    "enabled": true
  }
}
```

## Scope

The server accepts fixed operations. Channel arguments accept lowercase letters, digits and internal hyphens. Keep credentials out of configuration URLs. Site login stays in the remote browser profile.

The playback check samples the center of the focused fullscreen Plex window. Only the comparison result leaves the remote host. Missing evidence can produce `unverified`. The tools never change the system volume.
