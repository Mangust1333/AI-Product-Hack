from dataclasses import dataclass
from typing import List, Optional, Dict

@dataclass
class SubmitCommand:
    using_llm: str
    course_description: str
    teacher_task: str
    answer: str
    code_archive: str         # путь к zip-файлу
    github_url: str          # ссылка на GitHub
    task_html: str            # путь к HTML задания
    checklist_html: str 

@dataclass
class Correction:
    id: str
    line: int
    fragment: str
    text: str
    severity: str     # 'info' | 'warning' | 'error'
    category: str     # 'style' | 'logic' | 'grammar' | 'security' | 'performance'
    step: str         # 'lint' | 'test' | 'feedback' | 'rephrase' | 'improve' | 'restructure'
    file_path: str = ""  # ← ДОБАВЬ ЭТО ПОЛЕ

# Schema/BusinessLayer/Domain/dto/dto.py

@dataclass
class SubmissionResult:
    submission_id: int
    worker: str
    corrections: List[Correction]
    project_structure: Optional[List[str]] = None  # ["📁 src/", "  📄 main.py", ...]
    file_contents: Optional[Dict[str, str]] = None  # {"src/main.py": "print('hello')", ...}
    original_answer: Optional[str] = None
