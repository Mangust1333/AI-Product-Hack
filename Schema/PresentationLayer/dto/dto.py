from pydantic import BaseModel, Field
from typing import List, Literal, Dict
import uuid

# class InputJSON(BaseModel):
#     UsingLLM: str = Field(..., min_length=1)
#     CourseDescriptoon: str
#     TeacherTask: str
#     Answer: str

class InputJSON(BaseModel):
    UsingLLM: str = ""
    CourseDescriptoon: str = ""
    TeacherTask: str = ""
    Answer: str = ""
    code_archive: str         # путь к zip-файлу
    github_url: str          # ссылка на GitHub
    task_html: str            # путь к HTML задания
    checklist_html: str      # путь к HTML чек-листа

Severity = Literal['info', 'warning', 'error']
Category = Literal['style', 'logic', 'grammar', 'security', 'performance']
Step = Literal['lint', 'test', 'feedback', 'rephrase', 'improve', 'restructure']
WorkerType = Literal['CodeWorker', 'TextWorker']

class CorrectionInputFragment(BaseModel):
    Line: int
    Content: str

class CorrectionSuggestion(BaseModel):
    Text: str
    Severity: Severity
    Category: Category

class CorrectionDTO(BaseModel):
    CorrectionId: str = Field(default_factory=lambda: str(uuid.uuid4()))
    Step: Step
    InputFragment: CorrectionInputFragment
    Suggestion: CorrectionSuggestion
    FilePath: str = ""  

class OutputJSON(BaseModel):
    Worker: WorkerType
    SubmissionId: int
    Corrections: List[CorrectionDTO]
    # Рекомендуется: вернуть исходный Answer (или безопасную версию) для отображения
    OriginalAnswer: str | None = None
    FileContents: Dict[str, str]| None = None
    ProjectStructure: List[str] | None = None