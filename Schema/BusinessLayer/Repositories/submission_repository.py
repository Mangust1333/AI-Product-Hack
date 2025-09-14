from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Optional, Dict

from ..Domain.dto.dto import SubmitCommand, Correction, SubmissionResult

@dataclass
class StoredSubmission:
    submission_id: int
    cmd: SubmitCommand
    status: str            # 'RECEIVED' | 'PROCESSING' | 'DONE'
    worker: str | None     # 'CodeWorker' | 'TextWorker' | None
    corrections: List[Correction]
    project_structure: List[str]
    file_contents: Dict[str, str]
    # Можно расширять: created_at, updated_at


class SubmissionRepositoryPort(ABC):
    @abstractmethod
    async def create_submission(self, cmd: SubmitCommand) -> int:
        """Сохранить вход и вернуть ID."""

    @abstractmethod
    async def mark_processing(self, submission_id: int) -> None:
        """Обновить статус на PROCESSING (опц.)."""

    @abstractmethod
    async def save_result(self, submission_id: int, worker: str, corrections: List[Correction]) -> None:
        """Сохранить итоговые правки."""

    @abstractmethod
    async def get_submission_with_result(self, submission_id: int) -> StoredSubmission | None:
        """Вернуть данные + результат (если есть)."""

    @abstractmethod
    async def exists(self, submission_id: int) -> bool:
        ...

    @abstractmethod
    async def save_result_with_structure(
        self,
        submission_id: int,
        worker: str,
        corrections: List[Correction],
        project_structure: List[str],
        file_contents: Dict[str, str]
    ) -> None:
        ...