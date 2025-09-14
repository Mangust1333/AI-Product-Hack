from fastapi import APIRouter, Depends, HTTPException, status
from Schema.PresentationLayer.dto.dto import InputJSON, OutputJSON
from Schema.BusinessLayer.Services.abstract_submission_service import SubmissionAppService
from Schema.PresentationLayer.bootstrap.dependencies import get_submission_port


from Schema.BusinessLayer.Mapper.dto_mapper import input_json_to_command, result_to_output_json

api_router = APIRouter(prefix="/api", tags=["gateway"])

@api_router.post("/submit")
async def submit(data: InputJSON, port: SubmissionAppService = Depends(get_submission_port)):
    sid = await port.submit(input_json_to_command(data))
    return {"submissionId": sid}

@api_router.get("/result/{submission_id}", response_model=OutputJSON | dict)
async def get_result(submission_id: int, port: SubmissionAppService = Depends(get_submission_port)):
    result = result_to_output_json(await port.get_result(submission_id))
    if not result:
        return {"status": "PENDING"}
    return result