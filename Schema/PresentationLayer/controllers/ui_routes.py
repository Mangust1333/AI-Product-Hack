import httpx
from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import HTMLResponse
from jinja2 import Environment, PackageLoader, select_autoescape
from fastapi.templating import Jinja2Templates
import python_multipart
import pickle

from Schema.PresentationLayer.bootstrap.dependencies import get_submission_port
from Schema.BusinessLayer.Services.abstract_submission_service import SubmissionAppService
from Schema.PresentationLayer.dto.dto import InputJSON
from Schema.PresentationLayer.viewmodels.code_builder import build_project_code

from Schema.BusinessLayer.Mapper.dto_mapper import input_json_to_command, result_to_output_json

import os
import uuid
from pathlib import Path

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


env = Environment(
    loader=PackageLoader('Schema.PresentationLayer.ui', 'templates'),
    autoescape=select_autoescape(['html', 'xml'])
)

templates = Jinja2Templates(env=env)
ui_router = APIRouter(tags=["ui"])

@ui_router.get("/ui/submit", response_class=HTMLResponse)
async def submit_form(request: Request):
    return templates.TemplateResponse("submit.html", {"request": request})

# @ui_router.post("/ui/submit", response_class=HTMLResponse)
# async def submit_form_post(request: Request, port: SubmissionAppService = Depends(get_submission_port)):
#     form = await request.form()
#     data = InputJSON(
#         UsingLLM=form.get("UsingLLM") or "gpt-4",
#         CourseDescriptoon=form.get("CourseDescriptoon") or "",
#         TeacherTask=form.get("TeacherTask") or "",
#         Answer=form.get("Answer") or ""
#     )
#     submission_id = await port.submit(input_json_to_command(data))
#     print(submission_id)
#     # Редиректом можно, но покажем ссылку
#     return templates.TemplateResponse("submit.html", {
#         "request": request,
#         "submitted": True,
#         "submission_id": submission_id
#     })



@ui_router.post("/ui/submit", response_class=HTMLResponse)
async def submit_form_post(request: Request, port: SubmissionAppService = Depends(get_submission_port)):
    form = await request.form()

    # Создаем уникальную папку для этой отправки
    submission_dir = UPLOAD_DIR / str(uuid.uuid4())
    submission_dir.mkdir()

    # Поле: ссылка на GitHub (если выбран GitHub)
    github_url = form.get("github_url") or ""

    # Поле: архив с кодом (если выбран архив)
    code_archive_path = ""
    code_archive = form.get("code_archive")

    print('github_url and not code_archive_path')
    print(github_url and not code_archive_path)
    print('code_archive_path and not github_url')
    print(code_archive_path and not github_url)



    if code_archive and hasattr(code_archive, 'filename') and code_archive.filename:
        archive_path = submission_dir / code_archive.filename
        with open(archive_path, "wb") as f:
            f.write(await code_archive.read())
        code_archive_path = str(archive_path.resolve())

        # Если указан github_url — скачиваем репозиторий как ZIP
    if github_url and not code_archive_path:  # только если архив не был загружен вручную
        try:
            # Формируем URL для скачивания ZIP-архива (GitHub стандартный формат)
            branches = ["main", "master", "develop"]
            zip_url = None
            async with httpx.AsyncClient() as client:
                for branch in branches:
                    candidate_url = f"{github_url.rstrip('/')}/archive/refs/heads/{branch}.zip"
                    # 👇 Добавляем follow_redirects=True
                    response = await client.head(candidate_url, follow_redirects=True)
                    if response.status_code == 200:
                        zip_url = candidate_url
                        break

                if not zip_url:
                    # fallback: пробуем master без refs/heads/
                    zip_url = f"{github_url.rstrip('/')}/archive/master.zip"

                # Скачиваем ZIP — .get() по умолчанию следует редиректам
                response = await client.get(zip_url, follow_redirects=True)  # явно для ясности
                response.raise_for_status()

                # Имя файла — по URL репозитория
                repo_name = github_url.rstrip('/').split('/')[-1] if '/' in github_url else "repo"
                zip_filename = f"{repo_name}.zip"
                zip_path = submission_dir / zip_filename

                with open(zip_path, "wb") as f:
                    f.write(response.content)

                code_archive_path = str(zip_path.resolve())

        except Exception as e:
            print(f"Ошибка при скачивании репозитория: {e}")
            # Опционально: сообщить пользователю
            # raise HTTPException(status_code=400, detail=f"Не удалось скачать репозиторий: {str(e)}")

    # Поле: HTML задания
    task_html_path = ""
    task_html = form.get("task_html")
    if task_html and hasattr(task_html, 'filename') and task_html.filename:
        task_path = submission_dir / task_html.filename
        with open(task_path, "wb") as f:
            f.write(await task_html.read())
        task_html_path = str(task_path.resolve())

    # Поле: HTML чек-листа
    checklist_html_path = ""
    checklist_html = form.get("checklist_html")
    if checklist_html and hasattr(checklist_html, 'filename') and checklist_html.filename:
        checklist_path = submission_dir / checklist_html.filename
        with open(checklist_path, "wb") as f:
            f.write(await checklist_html.read())
        checklist_html_path = str(checklist_path.resolve())

    # Формируем данные для команды
    data = InputJSON(
        UsingLLM=form.get("UsingLLM") or "gpt-4",
        CourseDescriptoon=form.get("CourseDescriptoon") or "",
        TeacherTask=form.get("TeacherTask") or "",
        Answer=code_archive_path,  ## form.get("Answer") or "",
        # --- ВАЖНО: здесь подставляем пути к файлам ---
        code_archive=code_archive_path,      # путь к zip или пустая строка
        github_url=github_url,               # URL репозитория или пустая строка
        task_html=task_html_path,            # путь к HTML задания
        checklist_html=checklist_html_path   # путь к HTML чек-листа
    )
    print(data)
    # Отправляем в сервис
    submission_id = await port.submit(input_json_to_command(data))
    print(submission_id)

    print(f"Submission created: {submission_id}")

    return templates.TemplateResponse("submit.html", {
        "request": request,
        "submitted": True,
        "submission_id": submission_id
    })

@ui_router.get("/ui/review/{submission_id}", response_class=HTMLResponse)
async def review_page(request: Request, submission_id: int, port: SubmissionAppService = Depends(get_submission_port)):
    result_submission = await port.get_result(submission_id)
    result = result_to_output_json(result_submission)
    pickle.dump(result , open('result.pickle', 'wb'))

    if not result:
        return templates.TemplateResponse("review.html", {
            "request": request,
            "submission_id": submission_id,
            "pending": True,
            "lines": [],
            "corrections": [],
            "project_structure": []  # ← добавить
        })
    try:
        lines_vm = build_project_code(result)
        pickle.dump(lines_vm , open('lines_vm.pickle', 'wb'))
    except Exception as e:
        print(e)
    
    return templates.TemplateResponse("review.html", {
        "request": request,
        "submission_id": submission_id,
        "pending": False,
        "worker": result.Worker,
        "lines": lines_vm,
        "corrections": result.Corrections,
        "project_structure": result.ProjectStructure, # ← передаём в шаблон
        "result": result,
        "liens_vm": lines_vm
    })