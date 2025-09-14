from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional
from ..Domain.dto.dto import TeacherTask


class TeacherTaskRepositoryPort(ABC):
    """
    Репозиторий для хранения критериев от преподавателя (TeacherTask).
    """
    
    @abstractmethod
    async def save_teacher_task(self, submission_id: int, teacher_task: TeacherTask) -> None:
        """Сохранить TeacherTask для конкретного submission."""

    @abstractmethod
    async def get_teacher_task(self, submission_id: int) -> Optional[TeacherTask]:
        """Вернуть TeacherTask для конкретного submission."""

    @abstractmethod
    async def update_teacher_task(self, submission_id: int, teacher_task: TeacherTask) -> None:
        """Обновить TeacherTask (например, если ревьюер изменил критерии)."""

    @abstractmethod
    async def delete_teacher_task(self, submission_id: int) -> None:
        """Удалить TeacherTask (например, если submission отклонён)."""
