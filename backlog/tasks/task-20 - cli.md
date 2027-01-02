---
id: TASK-20
title: "Чистый CLI v0.3.0, все модели и uninstall"
status: Done
assignee: []
created_date: '2027-01-02 09:45'
labels: [cli, termux]
dependencies: []
priority: high
---

## Description

OpenSpec `cli-0.3.0`, 1.1–3.2. Перевести CLI на подкоманды, удалить узкие команды и `rollback`, добавить полный каталог моделей whisper.cpp, безопасный `uninstall` с `--purge`, обновить руководства миграции Termux:Boot и Termux:Widget для v0.3.0 и покрыть изменения тестами.

## Implementation Notes

`bin/whisperctl` использует отдельные подкоманды: `test` → `run`, `auto` → `boot`, `health` → `status --check`, `download`/`models` → `model [--download]`; `watch` и `migrate` остаются внутренними. `rollback` и `previous-install` удалены, автоматическое восстановление при сбое update сохранено.

Каталог из 33 официальных `ggml-*.bin` с SHA-256, размерами и `.en`-метаданными находится в `bin/whisper-download`; пресеты `small` и `turbo` сохранены, полный `ggml-small.bin` назван `small-f16`. `whisperctl uninstall` по умолчанию сохраняет данные, `--purge --yes` удаляет известные данные и помеченный helper, не трогая symlink, чужие файлы и кастомный движок.

Проверки: `tests/uninstall.py`, обновлённые `tests/update.py`, `tests/upgrade.sh`, `tests/widget.py`, `tests/transcription.py`, `tests/integration.sh`, `tests/emulator.sh`.
