from dataclasses import dataclass, field
from typing import List, Dict, Optional
from uuid import uuid4

@dataclass
class InputFragment:
    line: int
    content: str

@dataclass
class Suggestion:
    text: str
    severity: str  # info | warning | error
    category: str  # style | logic | grammar | security | performance

@dataclass
class Correction:
    correction_id: str = field(default_factory=lambda: str(uuid4()))
    step: str = ""
    input_fragment: Optional[InputFragment] = None
    suggestion: Optional[Suggestion] = None

@dataclass
class Submission:
    submission_id: int
    student_id: int
    input_json: Dict
    status: str = "RECEIVED"
    corrections: List[Correction] = field(default_factory=list)

@dataclass
class TeacherTask:
    teacher_task_id: int
    submission_id: int
    criteria: Dict  # словарь критериев оценки
