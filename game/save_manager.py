import json
import os


class SaveManager:
    VERSION = 1

    def __init__(self):
        base_folder = os.getenv("APPDATA") or os.path.expanduser("~")
        self.folder = os.path.join(base_folder, "MatrixBugHunt")
        self.path = os.path.join(self.folder, "save.json")
        self.data = self._load()

    def _empty_data(self):
        return {"version": self.VERSION, "completed": {}}

    def _load(self):
        if not os.path.exists(self.path):
            return self._empty_data()

        try:
            with open(self.path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, ValueError):
            self._keep_broken_file()
            return self._empty_data()

        if not isinstance(data, dict) or not isinstance(data.get("completed"), dict):
            self._keep_broken_file()
            return self._empty_data()

        return data

    def _keep_broken_file(self):
        try:
            os.replace(self.path, self.path + ".bak")
        except OSError:
            pass

    def save(self):
        temp_path = self.path + ".tmp"
        try:
            os.makedirs(self.folder, exist_ok=True)
            with open(temp_path, "w", encoding="utf-8") as file:
                json.dump(self.data, file, ensure_ascii=False, indent=2)
            os.replace(temp_path, self.path)
        except OSError:
            pass

    @staticmethod
    def level_key(world, number):
        return f"{world}-{number}"

    def get_result(self, world, number):
        return self.data["completed"].get(self.level_key(world, number))

    def is_completed(self, world, number):
        return self.get_result(world, number) is not None

    def complete_level(self, world, number, result):
        key = self.level_key(world, number)
        old_result = self.data["completed"].get(key)

        if old_result is None or result["stars"] >= old_result.get("stars", 0):
            self.data["completed"][key] = result

        self.save()
