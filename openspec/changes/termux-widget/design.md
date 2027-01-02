## Decisions

- Put regular executable files in `~/.shortcuts/whisperctl/`. Termux:Widget lists them as `whisperctl/<action>` and opens a foreground session. A successful interactive command waits for Enter so the result remains visible. Termux displays failed sessions with the exit code.
- Use the installed manager by absolute path. Each shortcut supplies one fixed action. It needs neither a checkout at runtime nor an additional service, API plugin or shell profile.
- Make setup independent of the model installer and the release manifest. Check all names before creating files, use exclusive creation, refuse symlink traversal and only remove scripts whose complete content matches.
- Resolve `uninstall.sh` itself and run the widget helper only from a complete checkout: the helper and sibling source files must be regular, unlinked and the helper must carry its marker. A standalone uninstaller copy skips automatic cleanup.

## Limitations

The widget lists actions. Status is a snapshot on demand. Android may keep the launcher visible after starting a session. Open Termux directly or tap its notification to see the result. Pinned copies on the home screen are managed by the launcher.
