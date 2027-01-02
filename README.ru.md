# whisperctl · управление Whisper в Termux

[English](README.md) · [Выпуск v0.2.3](https://github.com/saksonovdev/whisperctl/releases/tag/v0.2.3) · [Задачи](https://github.com/saksonovdev/whisperctl/issues) · [Разработка](AGENTS.md)

`whisperctl` запускает [whisper.cpp](https://github.com/ggml-org/whisper.cpp) на телефоне. После установки распознавание работает локально. Для проверки достаточно тестового WAV из исходников движка. Диктовку с микрофона выполняет отдельное приложение, например [SasayakiRU](https://github.com/saksonovdev/sasayaki-ru).

| Задача | Инструкция |
|---|---|
| Установить сервер и получить первый текст | [Чистый Termux → тестовый WAV](docs/termux.ru.md) |
| Управлять сервером с домашнего экрана | [Четыре кнопки Termux:Widget](docs/termux.ru.md#termuxwidget) |
| Подключить приложение или найти причину сбоя | [SasayakiRU](docs/termux.ru.md#клиент-и-автозапуск) · [Диагностика](docs/termux.ru.md#если-возникла-ошибка) |
| Обновить существующую установку | [Переход с v0.1.0 / v0.2.0, обновление и откат](docs/update.ru.md) |
| Поручить обновление агенту в Termux | [Готовое задание и пошаговая проверка](docs/agent-update.ru.md) |
| Проверить, что вошло в выпуск | [Карточки Backlog.md и требования OpenSpec](backlog.md) |

## Установка в Termux

Для первой установки нужны Python 3.10+ (установщик предложит его через `pkg`), сеть, несколько ГБ свободного места и Android 11+ (API 30) либо поддержка жёстких ссылок для загрузки весов. Работайте в приватном `$HOME` Termux. Если `command -v whisperctl` уже выводит путь, перейдите к [обновлению](docs/update.ru.md).

```sh
pkg update && pkg install git
git clone --branch v0.2.3 --depth 1 https://github.com/saksonovdev/whisperctl.git
cd whisperctl
bash install.sh --start
whisperctl status
whisperctl doctor
whisperctl test
```

Установщик ставит зависимости, при необходимости собирает whisper.cpp и загружает Small (~190 МБ), проверяя SHA-256. `--start` предназначен для первой установки.

`whisperctl doctor` проверяет готовность службы (четыре строки `OK`). `whisperctl test` отправляет комплектный WAV на настроенный локальный порт и выводит английскую фразу со словом `country`. Микрофон, прокси и перенаправления не используются. Если образца нет, [укажите свой тестовый WAV](docs/termux.ru.md#проверка).

## Настройки

В [конфигурации](whisper.conf.example) `~/.config/whisperctl/whisper.conf` используются пары `KEY=value`. Переменные окружения имеют приоритет. По умолчанию порт — `18765`, язык — `ru`, число потоков — `6`. Перед сменой порта или каталога состояния остановите свою службу.

- `whisperctl download turbo` — загрузить вторую модель (~574 МБ).
- Для автозапуска установите [Termux:Boot](https://github.com/termux/termux-boot/releases) из совместимого источника, откройте один раз, выполните `bash install.sh --boot`, затем `whisperctl enable`. Ограничения Android могут задержать старт.
- `bash uninstall.sh` останавливает службу и удаляет установленные скрипты, сохраняя модели, настройки, исходники и журнал. В `v0.2.3` [удалите ярлыки виджета отдельно](docs/termux.ru.md#termuxwidget). Из полного каталога исходников `main` скрипт также удаляет неизменённые ярлыки.
- [Параметры установки](README.md#setup).

## Команды

- `whisperctl start`, `stop`, `restart` — управление процессом.
- `whisperctl status`, `health`, `logs` — состояние, код проверки API и журнал.
- `whisperctl test [WAV] [--timeout СЕКУНДЫ]` — проверка распознавания без изменения настроек и запуска службы.
- `whisperctl model small` или `whisperctl model turbo` — выбор модели. Работающий сервер перезапустится.
- `whisperctl enable` — запустить и разрешить автозапуск. Для восстановления после перезагрузки настройте внешний вызов `whisperctl auto`, например в Termux:Boot.
- `whisperctl disable` — отключить автозапуск без остановки. `stop` приостанавливает автозапуск до команды `start` или `enable`.

Для клиента укажите базовый адрес `http://127.0.0.1:18765`. Полный путь запроса — `POST /v1/audio/transcriptions`. Сервер не требует ключа, к нему могут обращаться другие приложения на телефоне. Не открывайте порт в сеть.

Наблюдатель перезапускает завершившийся дочерний процесс с задержкой от 2 до 60 секунд. Он не отслеживает зависания и не переживает принудительную остановку Termux. Журнал менеджера содержит события службы без аудио и расшифровок. Запуск и смена модели требуют совпадения SHA-256.

## Проверки для разработчиков

`python3 tests/transcription.py` проверяет установленную команду на синтетическом WAV и локальном HTTP-сервере. `bash tests/bootstrap.sh` собирает движок, загружает Small и проверяет комплектный WAV во временном каталоге.

[Эмулятор Termux](https://github.com/saksonovdev/whisperctl/actions/workflows/termux.yml) запускается для PR и изменений в `main`, если затронуты команды, установщики, пример конфигурации, упаковка, тесты или сам Android workflow. Для остальных изменений доступен ручной запуск.
