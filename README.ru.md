# whisperctl · управление Whisper в Termux

[English](README.md) · [Выпуск v0.3.0](https://github.com/saksonovdev/whisperctl/releases/tag/v0.3.0) · [Задачи](https://github.com/saksonovdev/whisperctl/issues) · [Разработка](AGENTS.md)

`whisperctl` запускает [whisper.cpp](https://github.com/ggml-org/whisper.cpp) на телефоне. После установки распознавание работает локально. Для проверки достаточно тестового WAV из исходников движка. Диктовку с микрофона выполняет отдельное приложение, например [SasayakiRU](https://github.com/saksonovdev/sasayaki-ru).

| Задача | Инструкция |
|---|---|
| Установить сервер и получить первый текст | [Чистый Termux → тестовый WAV](docs/termux.ru.md) |
| Управлять сервером с домашнего экрана | [Четыре кнопки Termux:Widget](docs/termux.ru.md#termuxwidget) |
| Подключить приложение или найти причину сбоя | [SasayakiRU](docs/termux.ru.md#клиент-и-автозапуск) · [Диагностика](docs/termux.ru.md#если-возникла-ошибка) |
| Обновить существующую установку | [Переход с v0.1.0 / v0.2.0 / v0.2.3 и обновление](docs/update.ru.md) |
| Поручить обновление агенту в Termux | [Готовое задание и пошаговая проверка](docs/agent-update.ru.md) |
| Проверить, что вошло в выпуск | [Карточки Backlog.md и требования OpenSpec](backlog.md) |

## Установка в Termux

Для первой установки нужны Python 3.10+ (установщик предложит его через `pkg`), сеть, несколько ГБ свободного места и Android 11+ (API 30) либо поддержка жёстких ссылок для загрузки весов. Работайте в приватном `$HOME` Termux. Если `command -v whisperctl` уже выводит путь, перейдите к [обновлению](docs/update.ru.md).

```sh
pkg update && pkg install git
git clone --branch v0.3.0 --depth 1 https://github.com/saksonovdev/whisperctl.git
cd whisperctl
bash install.sh --start
whisperctl status
whisperctl doctor
whisperctl run
```

Установщик ставит зависимости, при необходимости собирает whisper.cpp и загружает Small (~190 МБ), проверяя SHA-256. `--start` предназначен для первой установки.

`whisperctl doctor` проверяет готовность службы (четыре строки `OK`). `whisperctl run` отправляет комплектный WAV на настроенный локальный порт и выводит английскую фразу со словом `country`. Микрофон, прокси и перенаправления не используются. Если образца нет, [укажите свой тестовый WAV](docs/termux.ru.md#проверка).

## Настройки

В [конфигурации](whisper.conf.example) `~/.config/whisperctl/whisper.conf` используются пары `KEY=value`. Переменные окружения имеют приоритет. По умолчанию порт — `18765`, язык — `ru`, число потоков — `6`. Перед сменой порта или каталога состояния остановите свою службу.

- `whisperctl model` — список всех официальных моделей. `whisperctl model --download ИМЯ` скачивает и проверяет модель, не меняя выбор; `whisperctl model ИМЯ` выбирает её. По умолчанию: `small` (~190 МБ), `turbo` (~574 МБ).
- Для автозапуска установите [Termux:Boot](https://github.com/termux/termux-boot/releases) из совместимого источника, откройте один раз, выполните `bash install.sh --boot`, затем `whisperctl enable`. Хук вызывает `whisperctl boot`. После перехода с v0.2.3 один раз выполните `bash install.sh --boot` из каталога v0.3.0.
- `whisperctl uninstall` останавливает службу и удаляет помеченные скрипты, boot-хук и неизменённые ярлыки Termux:Widget, сохраняя модели, конфигурацию, состояние и `~/whisper.cpp`. `--purge` дополнительно удаляет конфигурацию, состояние/журналы, известные модели и чистый `~/whisper.cpp`; в неинтерактивном режиме добавьте `--yes`. `bash uninstall.sh` остаётся legacy-путём для старых версий.
- [Параметры установки](README.md#setup).

## Команды

- `whisperctl start`, `stop`, `restart` — управление процессом.
- `whisperctl status [--json | --check]`, `logs [-f]` — состояние, код проверки готовности и журнал.
- `whisperctl run [WAV] [--timeout СЕКУНДЫ]` — проверка распознавания без изменения настроек и запуска службы; `--timeout` относится только к `run`.
- `whisperctl model` — список моделей, выбор и `--download`.
- `whisperctl enable` — запустить и разрешить автозапуск. Для восстановления после перезагрузки настройте внешний вызов `whisperctl boot`, например в Termux:Boot.
- `whisperctl disable` — отключить автозапуск без остановки. `stop` приостанавливает автозапуск до команды `start` или `enable`.
- `whisperctl update`, `uninstall` — обновление и удаление; `rollback` удалён, для смены версии используйте `uninstall --purge` и установку нужного тега.

Для клиента укажите базовый адрес `http://127.0.0.1:18765`. Полный путь запроса — `POST /v1/audio/transcriptions`. Сервер не требует ключа, к нему могут обращаться другие приложения на телефоне. Не открывайте порт в сеть.

Наблюдатель перезапускает завершившийся дочерний процесс с задержкой от 2 до 60 секунд. Он не отслеживает зависания и не переживает принудительную остановку Termux. Журнал менеджера содержит события службы без аудио и расшифровок. Запуск и смена модели требуют совпадения SHA-256. Доступны все официальные `ggml`-варианты моделей, включая `.en` и квантования; `small` остаётся пресетом q5_1, `turbo` — пресетом large-v3-turbo q5_0.

## Проверки для разработчиков

`python3 tests/transcription.py` проверяет установленную команду `whisperctl run` на синтетическом WAV и локальном HTTP-сервере. `python3 tests/uninstall.py` проверяет чистый CLI, каталог всех моделей, `logs -f` и режимы uninstall. `bash tests/bootstrap.sh` собирает движок, загружает Small и проверяет комплектный WAV во временном каталоге.

[Эмулятор Termux](https://github.com/saksonovdev/whisperctl/actions/workflows/termux.yml) запускается для PR и изменений в `main`, если затронуты команды, установщики, пример конфигурации, упаковка, тесты или сам Android workflow. Для остальных изменений доступен ручной запуск.
