import json
import os
import uuid
from datetime import datetime


class Task:

    def __init__(self, title, description, due_date, completed=False, task_id=None):
        self.task_id = task_id or str(uuid.uuid4())[:6]
        self.title = title
        self.description = description
        self.due_date = due_date
        self.completed = completed

    def to_dict(self):
        return {
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "completed": self.completed,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data["title"],
            description=data["description"],
            due_date=data["due_date"],
            completed=data.get("completed", False),
            task_id=data["task_id"],
        )