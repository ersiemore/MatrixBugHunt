<h1 align="center">Matrix: Bug Hunt</h1>

<p align="center">
  Пиксельная головоломка о коте Матриксе, сломанном сканере лапок и баге в коде на Python.
</p>
<p align="center">
  <a href="https://github.com/ersiemore/MatrixBugHunt/releases/latest/download/MatrixBugHunt.exe"><strong>Скачать игру для Windows x64 ↓</strong></a>
  &nbsp; · &nbsp;
  <a href="https://github.com/ersiemore/MatrixBugHunt/releases/latest">О релизе</a>
  &nbsp; · &nbsp;
  <a href="#управление">Управление</a>
  &nbsp; · &nbsp;
  <a href="#запуск-из-исходников">Запуск из исходников</a>
</p>

![Главное меню Matrix: Bug Hunt на фоне ночного города](screenshots/menu.png)

## BUG-001 · Дверь студии

Матрикс прикладывает лапу к сканеру, но дверь не открывается. На столе мигает ноутбук. Внутри — отчёт об ошибке, файл `door_access.py` и два теста. Сканер должен узнавать Матрикса и оставлять дверь закрытой для чужих котов.

| Ночная студия | Терминал с результатами тестов |
| :---: | :---: |
| [![Матрикс в комнате с ноутбуком и дверью](screenshots/firstlevel.png)](screenshots/firstlevel.png) | [![Редактор Python и результаты двух проверок](screenshots/terminal.png)](screenshots/terminal.png) |

В демоверсии доступен **один уровень** на русском языке. Попробуй получить три звезды. Первую дают за прохождение, вторую — за решение без подсказок, третью — если оба теста прошли с первой попытки. Время на оценку не влияет.

## Как начать

1. Скачай [MatrixBugHunt.exe](https://github.com/ersiemore/MatrixBugHunt/releases/latest/download/MatrixBugHunt.exe). Всё необходимое для игры уже внутри.
2. Переключись на английскую раскладку и запусти файл. В главном меню выбери **Играть → Начать уровень**.
3. Подойди к ноутбуку, нажми **E** и исправь ошибку. Запусти тесты. Когда оба пройдут, закрой терминал, подойди к двери и приложи лапу к сканеру.

## Управление

| Клавиши | Действие |
| --- | --- |
| `W` `A` `S` `D` или стрелки | Двигаться по студии |
| `E` | Воспользоваться ноутбуком, сканером или лежанкой |
| `F5` или `Ctrl + Enter` | Проверить решение |
| `F1` | Показать следующую подсказку. Всего их три |
| `Ctrl + A` · `Ctrl + Z` · `Tab` | Выделить весь код, отменить правку, вставить четыре пробела |
| `Esc` | Закрыть терминал или поставить игру на паузу |

Громкость и режим экрана меняются в **Настройках**. Для запуска в окне можно передать аргумент `--windowed`.

## Как это устроено

- [Сценарий уровня](game/levels/level_01.py) объединяет план комнаты, исходный код задачи, тестовые данные и подсказки.
- [Редактор](game/ui/code_editor.py) подсвечивает синтаксис и поддерживает отмену правок. [Терминал](game/ui/terminal.py) показывает, какой тест упал и чем результат отличается от ожидаемого.
- [Интерпретатор](game/logic/code_runner.py) разбирает код с помощью `ast.parse` и выполняет ограниченное подмножество Python. Число шагов и объём вывода ограничены. Проверки выполняет сама игра.
- [Сохранения](game/save_manager.py) хранят настройки и лучший результат по звёздам в JSON. На Windows файл лежит в `%APPDATA%\MatrixBugHunt\save.json`, на Linux — в `~/MatrixBugHunt/save.json`.

## Запуск из исходников

Проверено с **Python 3.14** и **pygame-ce 2.5.8**.

```bash
git clone https://github.com/ersiemore/MatrixBugHunt.git
cd MatrixBugHunt
```

<details>
<summary><strong>Windows · PowerShell</strong></summary>

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

</details>

<details>
<summary><strong>Linux · Bash</strong></summary>

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

</details>

<details>
<summary><strong>Сборка EXE · Windows x64</strong></summary>

В корне проекта создай виртуальное окружение, как в инструкции для Windows, и выполни команды в PowerShell.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m PyInstaller --clean MatrixBugHunt.spec
```

[Конфигурация PyInstaller](MatrixBugHunt.spec) включает в сборку графику, звуки, шрифты и иконку игры. Готовый файл появится в `dist\MatrixBugHunt.exe`.

</details>

---

Автор игры — [@ersiemore](https://github.com/ersiemore)
