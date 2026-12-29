# Project naming

Always write the project name as `whisperctl`, entirely in lowercase, including at the beginning of a sentence, in headings, release titles, documentation and UI labels.

## Development

Read [backlog.md](backlog.md) and the active OpenSpec change before implementing a task. Update the task card and matching checklist item together. Run `npm ci --ignore-scripts` and `npm run spec` with Node 24. On supported desktop systems use `npx --no-install backlog task list --plain`. Android ARM64 has no native Backlog.md CLI; edit the Markdown files directly. None of these tools is required for installation.
