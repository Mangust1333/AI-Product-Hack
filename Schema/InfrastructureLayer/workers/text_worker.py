from BusinessLayer.Domain.models import Submission
from BusinessLayer.Services import analysis_service, correction_service


class BaseWorker:
    def __init__(self):
        self.analysis_service = analysis_service()
        self.correction_service = correction_service()

    def process(self, submission: Submission):
        raise NotImplementedError
    
class TextWorker(BaseWorker):
    def process(self, submission: Submission):
        text = submission.input_json.get("Answer", "")
        corrections = self.analysis_service.analyze_text(text, {})
        for c in corrections:
            self.correction_service.add_correction(submission, c)
        submission.status = "COMPLETED"