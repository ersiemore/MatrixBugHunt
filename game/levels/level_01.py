LEVEL_01 = {
    "world": 1,
    "number": 1,
    "name": "Дверь студии",
    "select_lines": [
        "ДВЕРЬ СТУДИИ",
        "",
        "Сканер лапок сломался:",
        "Матрикс не может",
        "попасть в студию.",
        "Найди и исправь баг.",
    ],
    "background": "room/night_office.png",

    "movement_bounds": (60, 885, 1800, 155),
    "player_start": (650, 935),
    "blockers": [],

    "shelf_position": (200, 876),
    "shelf_size": (192, 384),

    "desk_image": "room/desk/desk.png",
    "desk_position": (960, 876),
    "desk_size": (288, 288),

    "door_position": (1600, 876),
    "door_size": (288, 384),
    "door_scanner_rect": (1530, 885, 200, 50),

    "laptop_size": (120, 120),
    "laptop_interaction_rect": (860, 885, 200, 45),

    "bed_position": (95, 915),
    "bed_size": (144, 60),
    "bed_rect": (40, 885, 140, 70),

    "objective_before": "Найди баг в коде у ноутбука",
    "objective_after": "Подойди к двери и приложи лапу к сканеру",

    "puzzle": {
        "file_name": "door_access.py",
        "report": [
            ("[BUG-001] Сканер лапок на двери студии", "yellow"),
            ("Матрикс прикладывает свою лапу, но дверь не открывается.", "text"),
            ("Чужие коты проходить не должны.", "text"),
        ],
        "starter_code": (
            "if matrix_paw:\n"
            "    door_open = False\n"
            "else:\n"
            "    door_open = False\n"
            "\n"
            'print("Лапа Матрикса:", matrix_paw, "Дверь открыта:", door_open)'
        ),
        "tests": [
            {
                "name": "test_own_paw",
                "inputs": {"matrix_paw": True},
                "expected": {"door_open": True},
            },
            {
                "name": "test_stranger_paw",
                "inputs": {"matrix_paw": False},
                "expected": {"door_open": False},
            },
        ],
        "hints": [
            "Посмотри на ветку if: что происходит, когда matrix_paw равно True?",
            "Лапа Матрикса нажала на сканер, а дверь всё равно получает False.",
            "Замени False на True во второй строке. Ветку else не трогай.",
        ],
    },
}
