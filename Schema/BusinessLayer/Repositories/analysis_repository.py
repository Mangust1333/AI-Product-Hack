from models import TeacherTask
from typing import Optional, Dict

class TeacherTaskRepository:
    """Хранилище для TeacherTask"""
    def __init__(self):
        self._storage: Dict[int, TeacherTask] = {}

    def save(self, task: TeacherTask) -> TeacherTask:
        self._storage[task.teacher_task_id] = task
        return task

    def get_by_id(self, teacher_task_id: int) -> Optional[TeacherTask]:
        return self._storage.get(teacher_task_id)

    def get_by_submission_id(self, submission_id: int) -> Optional[TeacherTask]:
        for task in self._storage.values():
            if task.submission_id == submission_id:
                return task
        return None
