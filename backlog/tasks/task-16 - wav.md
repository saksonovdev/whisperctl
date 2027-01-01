---
id: TASK-16
title: "Проверка локального распознавания WAV"
status: Done
assignee: []
created_date: '2027-01-01 13:23'
labels: [v0.2.3]
dependencies: []
priority: high
---

## Description

OpenSpec `local-wav-test`, 1.1. Команда `whisperctl test` для комплектного или явно указанного WAV. Проверить локальный порт, таймаут, непустой текст, отказ при ошибках и отсутствие записи в состояние. Сохранить поведение `doctor`.

## Implementation Notes

`tests/transcription.py` проверяет установленную команду и отказы без внешней сети. `tests/bootstrap.sh` проверяет оба варианта вызова на Small после повторной установки.
