from __future__ import annotations
from .abstract_submission_service import SubmissionAppService
from ..Domain.dto.dto import (
    SubmitCommand,
    SubmissionResult,
    Correction
)
from ..Repositories.submission_repository import SubmissionRepositoryPort
from ..Contracts.analysis import AnalysisPort


class SubmissionService(SubmissionAppService):
    """
    Application сервис. Не знает, как именно анализируется код — только вызывает анализатор.
    """
    def __init__(self, repo: SubmissionRepositoryPort, analyzer: AnalysisPort):
        self._repo = repo
        self._analyzer = analyzer

    async def submit(self, cmd: SubmitCommand) -> int:
        submission_id = await self._repo.create_submission(cmd)
        # Асинхронный запуск анализа
        await self._analyzer.dispatch(submission_id, cmd)
        return submission_id

    async def get_result(self, submission_id: int):
        stored = await self._repo.get_submission_with_result(submission_id)
        if not stored or stored.status != 'DONE':
            return None

        return SubmissionResult(
            submission_id=submission_id,
            worker=stored.worker or "CodeWorker",
            corrections=stored.corrections,
            original_answer=stored.cmd.answer,
            file_contents = stored.file_contents,
            project_structure = stored.project_structure
        )