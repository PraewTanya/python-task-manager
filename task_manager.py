import json
import os
import uuid
from datetime import datetime


class Task:
    """แทนข้อมูลงาน 1 รายการ"""

    def __init__(self, title, description, due_date, completed=False, task_id=None):
        self.task_id = task_id or str(uuid.uuid4())[:6]
        self.title = title
        self.description = description
        self.due_date = due_date
        self.completed = completed

    def to_dict(self):
        """แปลงอ็อบเจกต์ Task เป็น dictionary เพื่อบันทึกลง JSON"""
        return {
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "completed": self.completed,
        }

    @classmethod
    def from_dict(cls, data):
        """สร้างอ็อบเจกต์ Task จาก dictionary ที่โหลดมาจาก JSON"""
        return cls(
            title=data["title"],
            description=data["description"],
            due_date=data["due_date"],
            completed=data.get("completed", False),
            task_id=data["task_id"],
        )


class TaskManager:
    """จัดการรายการงานทั้งหมด รวมถึงการบันทึกและโหลดไฟล์ JSON"""

    def __init__(self, filename="tasks.json"):
        self.filename = filename
        self.tasks = []
        self.load_tasks()

    def load_tasks(self):
        """โหลดรายการงานจากไฟล์ JSON"""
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
        """บันทึกรายการงานทั้งหมดลงไฟล์ JSON"""
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(
                [task.to_dict() for task in self.tasks],
                file,
                ensure_ascii=False,
                indent=2,
            )

    def add_task(self, title, description, due_date):
        """เพิ่มงานใหม่และบันทึกลงไฟล์"""
        new_task = Task(title=title, description=description, due_date=due_date)
        self.tasks.append(new_task)
        self.save_tasks()
        return new_task

    def get_grouped_tasks(self):
        """แยกงานออกเป็น รอดำเนินการ และ เสร็จสิ้น"""
        pending = [t for t in self.tasks if not t.completed]
        completed = [t for t in self.tasks if t.completed]
        return pending, completed

    def mark_task_completed(self, task_id):
        """ทำเครื่องหมายว่างานเสร็จสิ้นตามรหัส ID"""
        for task in self.tasks:
            if task.task_id == task_id:
                task.completed = True
                self.save_tasks()
                return True
        return False

    def delete_task(self, task_id):
        """ลบงานตามรหัส ID"""
        for index, task in enumerate(self.tasks):
            if task.task_id == task_id:
                del self.tasks[index]
                self.save_tasks()
                return True
        return False

    def search_tasks(self, query):
        """ค้นหางานจากคำสำคัญ (ชื่อ/คำอธิบาย) หรือวันที่ครบกำหนด"""
        keyword = query.strip().lower()
        return [
            task
            for task in self.tasks
            if keyword in task.title.lower()
            or keyword in task.description.lower()
            or keyword in task.due_date.lower()
        ]


def validate_date(date_str):
    """ตรวจสอบว่ารูปแบบวันที่ถูกต้องตาม YYYY-MM-DD หรือไม่"""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def print_task_list(tasks, header):
    """แสดงรายการงานในรูปแบบที่อ่านง่าย"""
    print(f"\n--- {header} ({len(tasks)}) ---")
    if not tasks:
        print("  (ไม่มีรายการ)")
        return
    for task in tasks:
        print(f"  [ID: {task.task_id}] {task.title} | ครบกำหนด: {task.due_date}")
        if task.description:
            print(f"      รายละเอียด: {task.description}")


def main():
    manager = TaskManager()

    while True:
        print("\n=== Python Task Manager ===")
        print("1. เพิ่มงานใหม่")
        print("2. ดูงานทั้งหมด")
        print("3. ทำเครื่องหมายว่างานเสร็จสิ้น")
        print("4. ลบงาน")
        print("5. ค้นหางาน")
        print("6. ออกจากโปรแกรม")

        choice = input("เลือกเมนู (1-6): ").strip()

        if choice == "1":
            title = input("ชื่องาน: ").strip()
            if not title:
                print("ข้อผิดพลาด: ชื่องานห้ามว่าง")
                continue

            description = input("คำอธิบาย (ไม่บังคับ): ").strip()
            due_date = input("วันที่ครบกำหนด (YYYY-MM-DD): ").strip()
            if not validate_date(due_date):
                print("ข้อผิดพลาด: รูปแบบวันที่ไม่ถูกต้อง กรุณาใช้ YYYY-MM-DD เช่น 2026-12-31")
                continue

            task = manager.add_task(title, description, due_date)
            print(f"เพิ่มงานสำเร็จ! (ID: {task.task_id})")

        elif choice == "2":
            pending, completed = manager.get_grouped_tasks()
            print_task_list(pending, "รอดำเนินการ")
            print_task_list(completed, "เสร็จสิ้น")

        elif choice == "3":
            task_id = input("กรอก ID งานที่เสร็จสิ้น: ").strip()
            if not task_id:
                print("ข้อผิดพลาด: กรุณากรอก ID")
                continue
            if manager.mark_task_completed(task_id):
                print(f"อัปเดตสถานะงาน ID '{task_id}' เป็นเสร็จสิ้นแล้ว")
            else:
                print(f"ไม่พบงานที่มี ID '{task_id}'")

        elif choice == "4":
            task_id = input("กรอก ID งานที่ต้องการลบ: ").strip()
            if not task_id:
                print("ข้อผิดพลาด: กรุณากรอก ID")
                continue
            if manager.delete_task(task_id):
                print(f"ลบงาน ID '{task_id}' เรียบร้อยแล้ว")
            else:
                print(f"ไม่พบงานที่มี ID '{task_id}'")

        elif choice == "5":
            query = input("กรอกคำสำคัญหรือวันที่ครบกำหนด (YYYY-MM-DD): ").strip()
            if not query:
                print("ข้อผิดพลาด: กรุณากรอกคำค้นหา")
                continue
            results = manager.search_tasks(query)
            print_task_list(results, f"ผลการค้นหาสำหรับ '{query}'")

        elif choice == "6":
            print("ขอบคุณที่ใช้งาน Python Task Manager")
            break

        else:
            print("ข้อผิดพลาด: กรุณาเลือกเมนูหมายเลข 1 ถึง 6 เท่านั้น")


if __name__ == "__main__":
    main()