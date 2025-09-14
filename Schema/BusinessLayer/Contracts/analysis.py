from __future__ import annotations
from abc import ABC, abstractmethod
from ..Domain.dto.dto import SubmitCommand


class AnalysisPort(ABC):
    @abstractmethod
    async def dispatch(self, submission_id: int, cmd: SubmitCommand) -> None:
        """
        Запустить асинхронный анализ (не блокирует submit).
        Ответ сохраняет сам через репозиторий.
        """