from Schema.BusinessLayer.Services.abstract_submission_service import SubmissionAppService
from Schema.BusinessLayer.Services.submission_service import SubmissionService
# from Schema.InfrastructureLayer.Analysis.in_memory_analysis import InMemoryAnalysis
# from Schema.InfrastructureLayer.Analysis.in_memory_analysis_llm import InMemoryAnalysisLLM
from Schema.InfrastructureLayer.Analysis.in_memory_analysis_llm import InMemoryAnalysisLLM

from Schema.InfrastructureLayer.DataBases.in_memory_submission_repository import InMemorySubmissionRepository

repo = InMemorySubmissionRepository()
analysis = InMemoryAnalysisLLM(repo)
submission_service = SubmissionService(repo, analysis)

async def get_submission_port() -> SubmissionAppService:
    return submission_service