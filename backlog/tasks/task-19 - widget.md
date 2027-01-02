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

OpenSpec `termux-widget`, 1.1–1.3. Подключить к установленному `whisperctl` четыре действия с домашнего экрана: запуск, состояние, перезапуск и остановка. Проверить повторную установку, сохранность чужих файлов и ссылок, работу с наблюдателем и удаление. Описать настройку на русском и английском.

## Implementation Notes

`scripts/widget.py install` создаёт ярлыки для существующей установки, включая `v0.2.3`. `remove` оставляет службу работать. Проверки: `tests/widget.py` (конфликты, сбои записи, терминал), `tests/integration.sh` (наблюдатель и пауза) и `tests/bootstrap.sh` (Small и тестовый WAV). Сценарий `tests/emulator.sh` запускает сами скрипты в Termux.

По итогам ревью `tests/widget.py` также проверяет, что запуск `uninstall.sh` по ссылке или из отдельной копии не вызывает посторонний `scripts/widget.py`.

На одноразовом эмуляторе Android 15 ARM64 проверили добавление виджета через Launcher3 с Termux 0.118.3 и Termux:Widget 0.15.0. Все четыре ярлыка появились в списке. После нажатия Android оставил домашний экран открытым. Результат удалось увидеть как через значок Termux, так и через уведомление.
