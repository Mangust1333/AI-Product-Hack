from dataclasses import dataclass
from typing import List, Optional

@dataclass
class SubmitCommand:
    using_llm: str
    course_description: str
    teacher_task: str
    answer: str


@dataclass
class Correction:
    id: str
    line: int
    fragment: str
    text: str
    severity: str     # 'info' | 'warning' | 'error'
    category: str     # 'style' | 'logic' | 'grammar' | 'security' | 'performance'
    step: str         # 'lint' | 'test' | 'feedback' | 'rephrase' | 'improve' | 'restructure'


@dataclass
class SubmissionResult:
    submission_id: int
    worker: str                   # 'CodeWorker' | 'TextWorker'
    corrections: List[Correction]
    original_answer: Optional[str] = None