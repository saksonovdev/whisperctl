# whisperctl · управление Whisper в Termux
[Установка с нуля](docs/termux.ru.md) · [План разработки](backlog.md)


Независимый менеджер сервера whisper.cpp. Наблюдатель перезапускает завершившийся процесс с задержкой от 2 до 60 секунд. Зависания не отслеживает. Аудио и текст в журнал менеджера не записываются.

## Установка в Termux

```sh
pkg install git
git clone -b feat/termux-bootstrap https://github.com/saksonovdev/whisperctl.git
cd whisperctl
bash install.sh
whisperctl start
whisperctl status
```

Установщик ставит зависимости, при необходимости собирает whisper.cpp и загружает Small (~190 МБ), проверяя SHA-256. Перед запуском остановите другие службы на том же порту. Настройки: `~/.config/whisperctl/whisper.conf`. При смене порта или каталога состояния сначала остановите службу.

- `whisperctl download turbo` — загрузить вторую модель (~574 МБ).
- Для автозапуска установите [Termux:Boot](https://github.com/termux/termux-boot/releases) из совместимого источника, откройте один раз, выполните `bash install.sh --boot`, затем `whisperctl enable`. Ограничения Android могут задержать старт.
- `bash uninstall.sh` — остановить службу и удалить установленные скрипты, сохранив модели, настройки, исходники и журнал.
- [Параметры установки](README.md#setup).

## Команды

- `whisperctl start`, `stop`, `restart` — управление процессом.
- `whisperctl status`, `health`, `logs` — состояние, код проверки API и журнал.
- `whisperctl model small` или `whisperctl model turbo` — выбор модели. Работающий сервер перезапустится.
- `whisperctl enable` — запустить и разрешить автозапуск. Для восстановления после перезагрузки настройте внешний вызов `whisperctl auto`, например в Termux:Boot.
- `whisperctl disable` — отключить автозапуск без остановки. `stop` приостанавливает автозапуск до команды `start` или `enable`.

Адрес: `http://127.0.0.1:18765/v1/audio/transcriptions`. Сервер не требует ключа, к нему могут обращаться другие приложения на телефоне. Не запускайте два менеджера на одном порту.

Для диагностики используйте `whisperctl doctor`. Запуск и смена модели требуют совпадения SHA-256. Внешние веса с другими контрольными суммами не поддерживаются.
