from models import Submission, Correction
from typing import List


class CorrectionService:
    def add_correction(self, submission: Submission, correction: Correction):
        submission.corrections.append(correction)

    def get_corrections(self, submission: Submission) -> List[Correction]:
        return submission.corrections
