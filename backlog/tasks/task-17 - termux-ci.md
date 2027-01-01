---
id: TASK-17
title: "Проверка Termux на main и в pull request"
status: Done
assignee: []
created_date: '2027-01-01 13:23'
labels: [v0.2.3]
dependencies: [TASK-16]
priority: high
---

## Description

OpenSpec `local-wav-test`, 1.2. Запускать одноразовый AVD при изменениях установки, менеджера, конфигурации, тестов или Android workflow. Сохранить ручной запуск и изоляцию PR из форков. Проверить распознавание комплектного WAV установленной командой.

## Implementation Notes

Один фильтр путей для `push` в `main` и `pull_request`, включая сборку пакета. Новый коммит в PR отменяет устаревший прогон. В `tests/emulator.sh` проверяются образец после установки и явный путь после миграции. Ручной режим `verify_release` проверяет опубликованный тег.
