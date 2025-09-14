from ..Domain.dto.dto import SubmitCommand, SubmissionResult, Correction
from Schema.PresentationLayer.dto.dto import InputJSON, OutputJSON, CorrectionDTO, CorrectionInputFragment, CorrectionSuggestion

def input_json_to_command(dto: InputJSON) -> SubmitCommand:
    return SubmitCommand(
        using_llm=dto.UsingLLM,
        course_description=dto.CourseDescriptoon,
        teacher_task=dto.TeacherTask,
        answer=dto.Answer,
        code_archive=dto.code_archive,
        github_url=dto.github_url,
        task_html=dto.task_html,
        checklist_html=dto.checklist_html
    )

def result_to_output_json(result: SubmissionResult) -> OutputJSON:
    return OutputJSON(
        Worker=result.worker,
        SubmissionId=result.submission_id,
        Corrections=[
            CorrectionDTO(
                CorrectionId=c.id,
                Step=c.step,
                InputFragment=CorrectionInputFragment(Line=c.line, Content=c.fragment),
                Suggestion=CorrectionSuggestion(Text=c.text, Severity=c.severity, Category=c.category)
            )
            for c in result.corrections
        ],
        OriginalAnswer=result.original_answer
    )

# Schema/BusinessLayer/Mapper/dto_mapper.py

def result_to_output_json(result: SubmissionResult) -> OutputJSON:
    return OutputJSON(
        Worker=result.worker,
        SubmissionId=result.submission_id,
        Corrections=[
            CorrectionDTO(
                CorrectionId=c.id,
                Step=c.step,
                InputFragment=CorrectionInputFragment(Line=c.line, Content=c.fragment),
                Suggestion=CorrectionSuggestion(Text=c.text, Severity=c.severity, Category=c.category),
                FilePath=c.file_path  # ← ДОБАВЬ ЭТОТ АРГУМЕНТ
            )
            for c in result.corrections
        ],
        OriginalAnswer=result.original_answer,
        ProjectStructure=getattr(result, 'project_structure', []),
        FileContents=getattr(result, 'file_contents', {})
    )