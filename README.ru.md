# whisperctl · управление Whisper в Termux

Независимый менеджер сервера whisper.cpp. Наблюдатель перезапускает завершившийся процесс с задержкой от 2 до 60 секунд. Зависания не отслеживает. Аудио и текст в журнал менеджера не записываются.

Установите Git и Python 3.10+, соберите whisper.cpp с `WHISPER_BUILD_SERVER=ON`. Нужны `~/whisper.cpp/build/bin/whisper-server` и `~/.cache/whisper-models/ggml-small-q5_1.bin`. Для Turbo добавьте `ggml-large-v3-turbo-q5_0.bin`. [Команды установки и параметры](README.md#setup).

- `whisperctl start`, `stop`, `restart` — управление процессом.
- `whisperctl status`, `health`, `logs` — состояние, код проверки API и журнал.
- `whisperctl model small` или `whisperctl model turbo` — выбор модели. Работающий сервер перезапустится.
- `whisperctl enable` — запустить и разрешить автозапуск. Для восстановления после перезагрузки настройте внешний вызов `whisperctl auto`, например в Termux:Boot.
- `whisperctl disable` — отключить автозапуск без остановки. `stop` приостанавливает автозапуск до команды `start` или `enable`.

Адрес: `http://127.0.0.1:18765/v1/audio/transcriptions`. Сервер не требует ключа, к нему могут обращаться другие приложения на телефоне. Не запускайте два менеджера на одном порту.
