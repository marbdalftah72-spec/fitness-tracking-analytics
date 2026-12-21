"""Persistence: in-memory repository with atomic JSON file backing."""
import json
import os
import tempfile
import uuid

from .errors import DuplicateError, NotFoundError, StorageError
from .models import COLLECTIONS


class Repository:
    def __init__(self, path=None):
        self.path = path
        self.data = {name: {} for name in COLLECTIONS}
        if path and os.path.exists(path):
            self.load()

    # -- generic CRUD -------------------------------------------------
    def _collection(self, name):
        if name not in COLLECTIONS:
            raise StorageError(f"unknown collection {name!r}")
        return self.data[name]

    def add(self, collection, obj):
        store = self._collection(collection)
        if not obj.id:
            obj.id = uuid.uuid4().hex[:12]
        if obj.id in store:
            raise DuplicateError(f"{collection} id {obj.id!r} already exists")
        store[obj.id] = obj
        return obj

    def get(self, collection, obj_id):
        store = self._collection(collection)
        if obj_id not in store:
            raise NotFoundError(f"{collection} {obj_id!r} not found")
        return store[obj_id]

    def find(self, collection, obj_id):
        return self._collection(collection).get(obj_id)

    def all(self, collection):
        return list(self._collection(collection).values())

    def by_user(self, collection, user_id):
        return [o for o in self.all(collection) if getattr(o, "user_id", None) == user_id]

    def remove(self, collection, obj_id):
        store = self._collection(collection)
        if obj_id not in store:
            raise NotFoundError(f"{collection} {obj_id!r} not found")
        return store.pop(obj_id)

    def count(self, collection):
        return len(self._collection(collection))

    # -- persistence --------------------------------------------------
    def to_dict(self):
        return {name: [obj.to_dict() for obj in store.values()]
                for name, store in self.data.items()}

    def from_dict(self, payload):
        if not isinstance(payload, dict):
            raise StorageError("payload must be an object")
        new_data = {name: {} for name in COLLECTIONS}
        for name, cls in COLLECTIONS.items():
            for row in payload.get(name, []):
                obj = cls.from_dict(row)
                if not obj.id:
                    obj.id = uuid.uuid4().hex[:12]
                new_data[name][obj.id] = obj
        self.data = new_data
        return self

    def save(self, path=None):
        target = path or self.path
        if not target:
            return None  # in-memory only
        directory = os.path.dirname(os.path.abspath(target))
        os.makedirs(directory, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(self.to_dict(), fh, indent=2, sort_keys=True)
            os.replace(tmp, target)
        except OSError as exc:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise StorageError(str(exc)) from exc
        self.path = target
        return target

    def load(self, path=None):
        target = path or self.path
        try:
            with open(target, encoding="utf-8") as fh:
                payload = json.load(fh)
        except (OSError, json.JSONDecodeError) as exc:
            raise StorageError(f"cannot load {target}: {exc}") from exc
        self.from_dict(payload)
        self.path = target
        return self
