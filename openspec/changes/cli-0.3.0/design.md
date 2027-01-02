## Decisions

- Parse commands with subparsers so options such as `run --timeout`, `status --check`, `model --download` and `uninstall --purge` are scoped to their command.
- Remove narrow and legacy-facing commands from the public CLI: `health`, `download`, `models`, `test`, `auto` and `rollback`; keep `watch` and `migrate` only as internal entry points.
- Keep `small` mapped to `ggml-small-q5_1.bin` and `turbo` mapped to `ggml-large-v3-turbo-q5_0.bin`; expose all other official files by their stem, with `small-f16` for `ggml-small.bin`. `.en` models force the language to `en`.
- Put the model catalog in `bin/whisper-download` so the installed update bundle keeps its four files and remains compatible with the v0.2.3 updater.
- `uninstall` removes only marked files and unchanged generated shortcuts; `--purge` additionally removes known user data, a clean default `whisper.cpp` checkout and a marked `~/widget.py`, preserving symlinks, custom engine paths and unknown files. Destructive purge requires confirmation or `--yes`.
- The updater keeps staging, checksums and automatic recovery for failed replacements, but does not retain `previous-install`. Legacy migration rewrites an owned boot hook from `auto` to `boot`; v0.2.3 upgrades require one `bash install.sh --boot` step because the old updater cannot rewrite it.
