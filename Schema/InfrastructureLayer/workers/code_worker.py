from BusinessLayer.Domain.models import Submission
from BusinessLayer.Services import analysis_service, correction_service


class BaseWorker:
    def __init__(self):
        self.analysis_service = analysis_service()
        self.correction_service = correction_service()

    def process(self, submission: Submission):
        raise NotImplementedError
    
class CodeWorker(BaseWorker):
    def process(self, submission: Submission):
        code = submission.input_json.get("Answer", "")
        # Генерация исправлений через AnalysisService
        corrections = self.analysis_service.analyze_code(code, {})
        for c in corrections:
            self.correction_service.add_correction(submission, c)
        submission.status = "COMPLETED"