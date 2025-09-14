from typing import Optional, Dict
from Schema.BusinessLayer.Domain.dto.dto import TeacherTask
from Schema.BusinessLayer.Repositories.teacher_task_repository import TeacherTaskRepositoryPort


class InMemoryTeacherTaskRepository(TeacherTaskRepositoryPort):
    """
    InMemory-хранилище для TeacherTask.
    Ключ = submission_id, значение = TeacherTask.
    """

    def __init__(self):
        self._storage: Dict[int, TeacherTask] = {}

    async def save_teacher_task(self, submission_id: int, teacher_task: TeacherTask) -> None:
        self._storage[submission_id] = teacher_task

    async def get_teacher_task(self, submission_id: int) -> Optional[TeacherTask]:
        return self._storage.get(submission_id)

    async def update_teacher_task(self, submission_id: int, teacher_task: TeacherTask) -> None:
        if submission_id in self._storage:
            self._storage[submission_id] = teacher_task

    async def delete_teacher_task(self, submission_id: int) -> None:
        self._storage.pop(submission_id, None)
