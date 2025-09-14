from models import Submission, Correction
from typing import List

class CorrectionRepository:
    """Хранилище для Corrections"""
    def __init__(self):
        self._storage: List[Correction] = []

    def add_correction(self, submission: Submission, correction: Correction):
        submission.corrections.append(correction)
        self._storage.append(correction)

    def get_by_submission(self, submission: Submission) -> List[Correction]:
        return submission.corrections
