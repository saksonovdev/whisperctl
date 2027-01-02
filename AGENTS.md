# whisperctl

Если пользователь просит обновить установленный менеджер в Termux, следуйте [инструкции для агента](docs/agent-update.ru.md) ([English](docs/agent-update.md)). Правила ниже относятся к разработке и проверке проекта.

Работайте в отдельной ветке от `saksonovdev/whisperctl:main`. Перед изменениями сверьте `git status -sb`, теги и [карточки проекта](backlog.md). При изменении поведения проверьте [установку](openspec/specs/bootstrap/spec.md) и [обновление](openspec/specs/updates/spec.md). Для новых требований свяжите задачу с карточкой и изменением OpenSpec. Сохраняйте историю завершённых работ.

## Границы

- Менеджер работает на Python 3.10+ без пакетов pip. Node нужен только разработчикам. Сверяйте README и руководства на [русском](README.ru.md) и [английском](README.md) с командами соответствующего тега.
- Не запускайте установку, удаление, смену модели и обновления на рабочем Termux для тестирования. Используйте изолированные `HOME`, `PREFIX`, каталог состояния и свободный порт на `127.0.0.1`. Не завершайте чужие процессы.
- Сохраняйте проверку SHA-256, отказ от перезаписи чужих файлов и ссылок, блокировки и состояние службы при отказах. Проверяйте `--check`, `--dry-run`, повторную установку и восстановление отдельно. Не добавляйте в Git веса, тестовые записи, ключи или журналы.

## Проверка

Из корня полного клона с тегами `v0.1.0`, `v0.2.0` и `v0.2.3`, в Linux с Bash, Python 3 и GNU sed:

```sh
bash tests/integration.sh
bash tests/upgrade.sh
python3 tests/update.py
python3 tests/redirect.py
python3 tests/transcription.py
python3 tests/widget.py
python3 tests/uninstall.py
python3 tests/publish.py
python3 tests/test_port_closed.py
python3 scripts/package.py > /dev/null
git diff --check
```

Для [проверки планирования](.github/workflows/ci.yml) используйте Node 24:

```sh
npm ci --ignore-scripts --no-audit --no-fund
OPENSPEC_TELEMETRY=0 npm run spec
node node_modules/.bin/backlog task list --plain
```

`bash tests/bootstrap.sh` отдельно собирает настоящий движок, загружает Small и распознаёт тестовый WAV во временном каталоге. Требует сети, инструментов сборки и места. [Проверку на Android](.github/workflows/termux.yml) проводите на одноразовом эмуляторе. Для проверки опубликованного стабильного тега можно запустить `gh workflow run termux.yml --ref v0.3.0 -f verify_release=true`: в конце AVD обновится с v0.2.2 и проверит выбранный выпуск. Укажите среду, версии и пропущенные сценарии в PR. Не публикуйте пакет и не меняйте теги при проверке документации.
