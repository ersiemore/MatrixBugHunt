# Matrix Bug Hunt

[Одно-два предложения о сути игры. Например: аркада в стиле «Матрицы», где нужно ловить баги, пока код не рухнул.]

![Игровой процесс](screenshots/gameplay.png)

## Скачать и играть

Готовая версия для Windows лежит в разделе **[Releases](../../releases)**:

1. Откройте последний релиз.
2. Скачайте `MatrixBugHunt.exe`.
3. Запустите файл. Устанавливать ничего не нужно.

> Windows Defender может предупредить, что файл неизвестен. Это обычное дело для игр, собранных через PyInstaller без цифровой подписи. Нажмите «Подробнее» → «Выполнить в любом случае».

## Как играть

[Цель игры: что нужно сделать, чтобы выиграть или набрать очки.]

### Управление

| Клавиша | Действие |
|---|---|
| [← →] | [движение] |
| [Пробел] | [действие] |
| [Esc] | [пауза или выход] |

## Скриншоты

| Меню | Игра |
|---|---|
| ![Меню](screenshots/menu.png) | ![Игра](screenshots/gameplay.png) |

## Запуск из исходников

Нужен Python 3.10 или новее.

```bash
git clone https://github.com/[ТВОЙ_НИК]/matrix-bug-hunt.git
cd matrix-bug-hunt
python -m venv .venv
```

Активируйте виртуальное окружение:

- Linux и macOS: `source .venv/bin/activate`
- Windows: `.venv\Scripts\activate`

Установите зависимости и запустите игру:

```bash
pip install -r requirements.txt
python main.py
```

## Сборка exe

Windows-версия собирается автоматически через GitHub Actions, когда в репозиторий отправляется тег версии:

```bash
git tag v1.0.0
git push origin v1.0.0
```

Готовый `MatrixBugHunt.exe` появляется в разделе Releases.

Собрать игру у себя:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name MatrixBugHunt --add-data "assets:assets" main.py
```

На Windows в `--add-data` вместо двоеточия используется точка с запятой: `"assets;assets"`. Готовый файл появится в папке `dist`.

## Структура проекта

```
matrix-bug-hunt/
├── main.py              # точка входа
├── game/                # код игры
│   ├── app.py           # главный класс Game
│   └── asset_manager.py # загрузка картинок, шрифтов и звуков
├── assets/              # картинки, шрифты, звуки
├── screenshots/         # скриншоты для README
├── requirements.txt     # зависимости
└── .github/workflows/   # автосборка exe
```

## Технологии

- Python
- [pygame-ce](https://pyga.me/): игровой движок

## Планы

- [ ] [Например: таблица рекордов]
- [ ] [Например: звуки и музыка]
- [ ] [Например: новые уровни]

## Автор

[Имя или ник] · [ссылка на GitHub]
