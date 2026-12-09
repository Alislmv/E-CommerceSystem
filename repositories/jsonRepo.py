import json
import os
from pathlib import Path

from exceptions.customExceptions import PersistenceError


class JsonRepo:
    def __init__(self, filePath, idField="id"):
        self.filePath = Path(filePath)
        self.idField = idField

    def read(self):
        self.filePath.parent.mkdir(parents=True, exist_ok=True)
        if not self.filePath.exists():
            self.write([])
            return []

        try:
            content = self.filePath.read_text(encoding="utf-8")
        except (OSError, PermissionError) as error:
            raise PersistenceError(
                f"Could not read {self.filePath}: {error}"
            ) from error

        if not content.strip():
            self.write([])
            return []

        try:
            data = json.loads(content)
        except json.JSONDecodeError as error:
            raise PersistenceError(
                f"Invalid JSON in {self.filePath} at line {error.lineno}"
            ) from error

        if not isinstance(data, list):
            raise PersistenceError(f"{self.filePath} must contain a JSON list")
        if any(not isinstance(item, dict) for item in data):
            raise PersistenceError(f"Every entry in {self.filePath} must be an object")
        return data

    def write(self, data):
        if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
            raise TypeError("JSON repository data must be a list of dictionaries")

        self.filePath.parent.mkdir(parents=True, exist_ok=True)
        temporaryPath = self.filePath.with_suffix(self.filePath.suffix + ".tmp")
        try:
            temporaryPath.write_text(
                json.dumps(data, ensure_ascii=False, indent=4),
                encoding="utf-8",
            )
            os.replace(temporaryPath, self.filePath)
        except (OSError, PermissionError, TypeError) as error:
            raise PersistenceError(
                f"Could not write {self.filePath}: {error}"
            ) from error
        finally:
            if temporaryPath.exists():
                temporaryPath.unlink()

    def getAll(self):
        return self.read()

    def getById(self, itemId):
        itemId = str(itemId)
        return next(
            (item for item in self.read() if str(item.get(self.idField)) == itemId),
            None,
        )

    def add(self, data):
        if not isinstance(data, dict):
            raise TypeError("Repository entries must be dictionaries")
        records = self.read()
        itemId = data.get(self.idField)
        if itemId is not None and any(
            str(record.get(self.idField)) == str(itemId) for record in records
        ):
            raise ValueError(f"Duplicate {self.idField}: {itemId}")
        records.append(data)
        self.write(records)
        return data

    def update(self, itemId, data):
        itemId = str(itemId)
        records = self.read()
        for index, record in enumerate(records):
            if str(record.get(self.idField)) == itemId:
                updated = {**record, **data, self.idField: record.get(self.idField)}
                records[index] = updated
                self.write(records)
                return updated
        return None

    def delete(self, itemId):
        itemId = str(itemId)
        records = self.read()
        remaining = [
            record
            for record in records
            if str(record.get(self.idField)) != itemId
        ]
        if len(remaining) == len(records):
            return False
        self.write(remaining)
        return True
