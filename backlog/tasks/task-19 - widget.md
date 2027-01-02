---
id: TASK-19
title: "Управление whisper-server через Termux:Widget"
status: Done
assignee: []
created_date: '2027-01-02 03:56'
labels: [termux]
dependencies: []
priority: medium
---

## Description

OpenSpec `termux-widget`, 1.1–1.2. Подключить к установленному `whisperctl` четыре действия с домашнего экрана: запуск, состояние, перезапуск и остановка. Проверить повторную установку, сохранность чужих файлов и ссылок, работу с наблюдателем и удаление. Описать настройку на русском и английском.

## Implementation Notes

`scripts/widget.py install` создаёт ярлыки для существующей установки, включая `v0.2.3`. `remove` оставляет службу работать. Проверки: `tests/widget.py` (конфликты, сбои записи, терминал), `tests/integration.sh` (наблюдатель и пауза) и `tests/bootstrap.sh` (Small и тестовый WAV). Сценарий `tests/emulator.sh` запускает сами скрипты в Termux. Добавление виджета и нажатие кнопок на домашнем экране проверяются вручную.

По итогам ревью `tests/widget.py` также проверяет, что запуск `uninstall.sh` по ссылке или из отдельной копии не вызывает посторонний `scripts/widget.py`.
