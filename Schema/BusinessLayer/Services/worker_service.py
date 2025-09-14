from __future__ import annotations
from typing import List
from ..Domain.dto.dto import Correction
from ..Repositories.submission_repository import SubmissionRepositoryPort
from .correction_service import CorrectionService


class WorkerService:
    """
    Сервис для сохранения результатов работы воркеров (CodeWorker / TextWorker).
    """

    def __init__(self, submission_repo: SubmissionRepositoryPort, correction_service: CorrectionService):
        self._submission_repo = submission_repo
        self._correction_service = correction_service

    async def mark_processing(self, submission_id: int) -> None:
        """Пометить работу как PROCESSING."""
        await self._submission_repo.mark_processing(submission_id)

    async def save_worker_result(
        self,
        submission_id: int,
        worker: str,
        corrections: List[Correction]
    ) -> None:
        """
        Сохранить результат анализа от воркера.
        """
        # Сохраняем общий статус
        await self._submission_repo.save_result(submission_id, worker, corrections)
        # Сохраняем все исправления
        await self._correction_service.add_corrections(submission_id, corrections)
