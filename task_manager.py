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
        
class TaskManager:

    def __init__(self, filename="tasks.json"):
        self.filename = filename
        self.tasks = []
        self.load_tasks()

    def load_tasks(self):
        if not os.path.exists(self.filename):
            self.tasks = []
            return
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                data = json.load(file)
                self.tasks = [Task.from_dict(item) for item in data]
        except (json.JSONDecodeError, KeyError, OSError):
            print("คำเตือน: ไม่สามารถอ่านไฟล์ข้อมูลเดิมได้ กำลังเริ่มต้นด้วยรายการว่าง")
            self.tasks = []

    def save_tasks(self):
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(
                [task.to_dict() for task in self.tasks],
                file,
                ensure_ascii=False,
                indent=2,
            )

    def add_task(self, title, description, due_date):
        new_task = Task(title=title, description=description, due_date=due_date)
        self.tasks.append(new_task)
        self.save_tasks()
        return new_task

    def get_grouped_tasks(self):
        pending = [t for t in self.tasks if not t.completed]
        completed = [t for t in self.tasks if t.completed]
        return pending, completed

    def mark_task_completed(self, task_id):
        for task in self.tasks:
            if task.task_id == task_id:
                task.completed = True
                self.save_tasks()
                return True
        return False

    def delete_task(self, task_id):
        for index, task in enumerate(self.tasks):
            if task.task_id == task_id:
                del self.tasks[index]
                self.save_tasks()
                return True
        return False