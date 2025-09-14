from __future__ import annotations
import asyncio
import uuid
import re
from typing import List

from Schema.BusinessLayer.Contracts.analysis import AnalysisPort
from Schema.BusinessLayer.Repositories.submission_repository import SubmissionRepositoryPort
from Schema.BusinessLayer.Domain.dto.dto import SubmitCommand, Correction


CODE_HINT_KEYWORDS = ('def ', '{', 'class ', 'function ', ';', 'import ')
MAX_TEXT_SENTENCE = 160


class InMemoryAnalysis(AnalysisPort):
    """
    Простейшая реализация:
    - определяет code/text
    - генерирует фиктивные (но правдоподобные) Corrections по эвристикам
    - сохраняет результат через репозиторий
    """
    def __init__(self, repo: SubmissionRepositoryPort, artificial_delay: float = 1.2):
        self._repo = repo
        self._delay = artificial_delay

    async def dispatch(self, submission_id: int, cmd: SubmitCommand) -> None:
        asyncio.create_task(self._run(submission_id, cmd))

    async def _run(self, submission_id: int, cmd: SubmitCommand):
        # Имитируем асинхронность
        await self._repo.mark_processing(submission_id)
        await asyncio.sleep(self._delay)

        answer = cmd.answer
        worker = self._detect_worker(answer)
        corrections: List[Correction] = []

        if worker == 'CodeWorker':
            corrections = self._analyse_code(answer)
        else:
            corrections = self._analyse_text(answer)

        if not corrections:
            corrections = [Correction(
                id=str(uuid.uuid4()),
                line=1,
                fragment=answer.splitlines()[0] if answer.splitlines() else '',
                text="Замечаний не найдено.",
                severity="info",
                category="style",
                step="feedback"
            )]

        await self._repo.save_result(submission_id, worker, corrections)

    # -------- классификатор
    def _detect_worker(self, answer: str) -> str:
        score = 0
        for kw in CODE_HINT_KEYWORDS:
            if kw in answer:
                score += 1
        if re.search(r'\bfor\b|\bwhile\b|\bif\b', answer):
            score += 1
        if re.search(r'[{};=]', answer):
            score += 1
        return 'CodeWorker' if score >= 2 else 'TextWorker'

    # -------- code analysis
    def _analyse_code(self, answer: str) -> List[Correction]:
        res: List[Correction] = []
        lines = answer.splitlines()
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if 'TODO' in line:
                res.append(Correction(
                    id=str(uuid.uuid4()),
                    line=i,
                    fragment=stripped,
                    text="Уберите TODO или выполните задачу.",
                    severity="warning",
                    category="style",
                    step="feedback"
                ))
            if 'print(' in line and ('debug' in line.lower() or 'dbg' in line.lower()):
                res.append(Correction(
                    id=str(uuid.uuid4()),
                    line=i,
                    fragment=stripped,
                    text="Отладочный print замените на логгер.",
                    severity="info",
                    category="performance",
                    step="lint"
                ))
            if len(line) > 120:
                res.append(Correction(
                    id=str(uuid.uuid4()),
                    line=i,
                    fragment=stripped[:60] + '...' if len(stripped) > 60 else stripped,
                    text="Строка слишком длинная (>120 символов). Подумайте о рефакторинге.",
                    severity="info",
                    category="style",
                    step="lint"
                ))
            if re.search(r'\b\d{3,}\b', line):
                res.append(Correction(
                    id=str(uuid.uuid4()),
                    line=i,
                    fragment=stripped,
                    text="Магическое число: выделите в константу.",
                    severity="warning",
                    category="style",
                    step="improve"
                ))
        return res

    # -------- text analysis
    def _analyse_text(self, answer: str) -> List[Correction]:
        res: List[Correction] = []
        lines = answer.splitlines()
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if not stripped:
                continue
            # Длинное предложение
            if len(stripped) > MAX_TEXT_SENTENCE:
                res.append(Correction(
                    id=str(uuid.uuid4()),
                    line=i,
                    fragment=stripped[:70] + '...' if len(stripped) > 70 else stripped,
                    text="Слишком длинное предложение — разделите на 2–3 более коротких.",
                    severity="warning",
                    category="style",
                    step="rephrase"
                ))
            if stripped.lower().count('очень') > 1:
                res.append(Correction(
                    id=str(uuid.uuid.uuid4()),
                    line=i,
                    fragment=stripped,
                    text="Повтор слова 'очень' — уберите лишние для большей выразительности.",
                    severity="info",
                    category="grammar",
                    step="feedback"
                ))
            if re.search(r'\bтипа\b|\bкак бы\b', stripped.lower()):
                res.append(Correction(
                    id=str(uuid.uuid4()),
                    line=i,
                    fragment=stripped,
                    text="Разговорные слова 'типа', 'как бы' сделают текст менее формальным.",
                    severity="info",
                    category="style",
                    step="improve"
                ))
        return res