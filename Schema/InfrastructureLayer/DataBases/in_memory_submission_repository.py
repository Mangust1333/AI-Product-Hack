from __future__ import annotations
import asyncio
from typing import Dict, List
from Schema.BusinessLayer.Repositories.submission_repository import (
    SubmissionRepositoryPort,
    StoredSubmission
)
from Schema.BusinessLayer.Domain.dto.dto import SubmitCommand, Correction


class InMemorySubmissionRepository(SubmissionRepositoryPort):
    """
    НЕ потокобезопасен для продакшна.
    Для Concurrent/FastAPI Фактически ok (GIL + event loop), но при высокой нагрузке стоит добавить locks.
    """
    def __init__(self):
        self._counter = 1
        self._data: Dict[int, StoredSubmission] = {}

    async def create_submission(self, cmd: SubmitCommand) -> int:
        sid = self._counter
        self._counter += 1
        self._data[sid] = StoredSubmission(
            submission_id=sid,
            cmd=cmd,
            status='RECEIVED',
            worker=None,
            corrections=[],
            project_structure=[],    # ← добавлено
            file_contents={}         # ← добавлено
        )
        return sid

    async def mark_processing(self, submission_id: int) -> None:
        rec = self._data.get(submission_id)
        if rec:
            rec.status = 'PROCESSING'

    async def save_result(self, submission_id: int, worker: str, corrections: List[Correction]) -> None:
        rec = self._data.get(submission_id)
        if not rec:
            return
        rec.worker = worker
        rec.corrections = corrections
        rec.status = 'DONE'

    # --- НОВЫЙ МЕТОД ---
    async def save_result_with_structure(
        self,
        submission_id: int,
        worker: str,
        corrections: List[Correction],
        project_structure: List[str],
        file_contents: Dict[str, str]
    ) -> None:
        rec = self._data.get(submission_id)
        rec.corrections = corrections
        rec.worker = worker
        rec.project_structure = project_structure
        rec.file_contents = file_contents
        rec.status = 'DONE'

        if not rec:
            return
        rec.worker = worker
        rec.corrections = corrections
        rec.project_structure = project_structure
        rec.file_contents = file_contents
        rec.status = 'DONE'

    async def get_submission_with_result(self, submission_id: int):
        return self._data.get(submission_id)

    async def exists(self, submission_id: int) -> bool:
        return submission_id in self._data