from typing import List, Optional, Dict
from Schema.BusinessLayer.Domain.dto.dto import SubmitCommand, Correction
from Schema.BusinessLayer.Repositories.correction_repository import CorrectionRepositoryPort


class InMemoryCorrectionRepository(CorrectionRepositoryPort):
    """
    InMemory-хранилище для исправлений (Corrections).
    Ключ = submission_id, значение = список исправлений.
    """

    def __init__(self):
        self._storage: Dict[int, List[Correction]] = {}

    async def save_corrections(self, submission_id: int, corrections: List[Correction]) -> None:
        self._storage[submission_id] = corrections

    async def get_corrections(self, submission_id: int) -> List[Correction]:
        return self._storage.get(submission_id, [])

    async def get_correction(self, correction_id: str) -> Optional[Correction]:
        for corrections in self._storage.values():
            for correction in corrections:
                if correction.correction_id == correction_id:
                    return correction
        return None

    async def delete_corrections(self, submission_id: int) -> None:
        self._storage.pop(submission_id, None)
