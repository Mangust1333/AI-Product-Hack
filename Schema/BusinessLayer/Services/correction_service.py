from __future__ import annotations
from typing import List
from ..Domain.dto.dto import Correction
from ..Repositories.correction_repository import CorrectionRepositoryPort


class CorrectionService:
    """
    Управление правками (Corrections) для Submission.
    """

    def __init__(self, repo: CorrectionRepositoryPort):
        self._repo = repo

    async def add_corrections(self, submission_id: int, corrections: List[Correction]) -> None:
        await self._repo.save_corrections(submission_id, corrections)

    async def get_corrections(self, submission_id: int) -> List[Correction]:
        return await self._repo.get_corrections(submission_id)
