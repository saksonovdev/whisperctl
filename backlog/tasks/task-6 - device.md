---
id: TASK-6
title: "Проверка на чистом Android"
status: Done
assignee: []
created_date: '2026-12-29 12:11'
labels: [v0.2.0]
dependencies: []
priority: high
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
OpenSpec: bootstrap-termux, шаг 1.6.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 На чистом Termux проверить установку пакетов, автозапуск после перезагрузки и удаление.
<!-- AC:END -->

Проверено на Android API 33 x86_64: [GitHub Actions 52607531223](https://github.com/saksonovdev/whisperctl/actions/runs/52607531223), SHA 0570b69. Счётчик загрузок 1 → 2, автоматический запуск без ручного старта, после удаления — ECONNREFUSED. Проверка не охватывает ограничения отдельных прошивок.
