from abc import ABC, abstractmethod
from ..Domain.dto.dto import SubmitCommand, SubmissionResult

class SubmissionAppService(ABC):
    @abstractmethod
    async def submit(self, cmd: SubmitCommand) -> int: ...
    @abstractmethod
    async def get_result(self, submission_id: int) -> SubmissionResult | None: ...