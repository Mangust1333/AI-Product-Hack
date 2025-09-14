from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Optional
from ..Domain.dto.dto import Correction


class CorrectionRepositoryPort(ABC):
    """
    Репозиторий для управления исправлениями (Corrections).
    """
    
    @abstractmethod
    async def save_corrections(self, submission_id: int, corrections: List[Correction]) -> None:
        """Сохранить список исправлений для конкретного submission."""

    @abstractmethod
    async def get_corrections(self, submission_id: int) -> List[Correction]:
        """Вернуть все исправления для конкретного submission."""

    @abstractmethod
    async def get_correction(self, correction_id: str) -> Optional[Correction]:
        """Найти одно исправление по его UUID."""

    @abstractmethod
    async def delete_corrections(self, submission_id: int) -> None:
        """Удалить все исправления по submission."""
