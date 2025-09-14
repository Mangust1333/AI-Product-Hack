# in_memory_analysis.py (полная реализация с поддержкой ZIP)

from __future__ import annotations
import asyncio
import uuid
import re
import tempfile
import zipfile
import os
import json
from typing import List, Dict, Any, Tuple
from pathlib import Path
from Schema.BusinessLayer.Contracts.analysis import AnalysisPort
from Schema.BusinessLayer.Repositories.submission_repository import SubmissionRepositoryPort
from Schema.BusinessLayer.Domain.dto.dto import SubmitCommand, Correction

# Импортируем граф из agent.py
# from Schema.InfrastructureLayer.Analysis.agent_ollama import graph
from Schema.InfrastructureLayer.Analysis.agent import graph  # ← ключевая интеграция!

# Если utils.py существует — импортируй оттуда. Если нет — вставляем сюда:
# --- НАЧАЛО ВСТАВКИ ИЗ app.py / utils.py ---
def build_project_tree_and_read_files(root_dir: str) -> Tuple[str, Dict[str, str]]:
    """
    Строит текстовое дерево проекта и читает содержимое всех файлов.
    Возвращает: (tree_str, file_contents_dict)
    """
    tree_lines = []
    file_contents = {}

    def add_to_tree(path: Path, prefix=""):
        if path.is_file():
            tree_lines.append(f"{prefix}📄 {path.name}")
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    file_contents[str(path.relative_to(root_dir))] = f.read()
            except Exception:
                file_contents[str(path.relative_to(root_dir))] = "<не удалось прочитать>"
        elif path.is_dir():
            tree_lines.append(f"{prefix}📁 {path.name}/")
            children = sorted(path.iterdir())
            for i, child in enumerate(children):
                is_last = i == len(children) - 1
                extension = "└── " if is_last else "├── "
                add_to_tree(child, prefix + ("    " if is_last else "│   "))

    root_path = Path(root_dir)
    tree_lines.append(f"📁 {root_path.name}/")
    for item in sorted(root_path.iterdir()):
        add_to_tree(item, "")

    return "\n".join(tree_lines), file_contents

def parse_project_pretty(root_dir: str) -> Tuple[List[str], Dict[str, str]]:
    """
    Аналогично: возвращает список строк структуры и словарь содержимого файлов.
    """
    proj_struct = []
    file_contents = {}

    def walk_dir(path: Path, depth=0):
        indent = "  " * depth
        if path.is_file():
            proj_struct.append(f"{indent}📄 {path.name}")
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    rel_path = str(path.relative_to(root_dir))
                    file_contents[rel_path] = f.read()
            except Exception:
                rel_path = str(path.relative_to(root_dir))
                file_contents[rel_path] = "<не удалось прочитать>"
        elif path.is_dir():
            proj_struct.append(f"{indent}📁 {path.name}/")
            for child in sorted(path.iterdir()):
                walk_dir(child, depth + 1)

    root_path = Path(root_dir)
    proj_struct.append(f"📁 {root_path.name}/")
    for item in sorted(root_path.iterdir()):
        walk_dir(item, 1)

    return proj_struct, file_contents

def parse_project(dir_path):
    files_content = {}
    project_structure = []

    for (root, dirs, files) in os.walk(dir_path):
        for fn in files:
            file_path = os.path.join(root, fn)
            if file_path.endswith('.py'):
                project_structure.append(file_path)
            try:
                if (not re.search(r'.*(/|\\\\)(data|postman_collection)(/|\\\\).*', file_path) or 
                    not fn == 'package-lock.json' or
                    not fn == '.gitignore'):
                    with open(file_path, 'r', encoding='utf-8') as f:
                        cont = ''.join([f'line {i+1}: {line}' for i, line in enumerate(f.readlines())])
                        files_content[file_path] = cont
            except:
                pass
    
    return project_structure, files_content
# --- КОНЕЦ ВСТАВКИ ---

CODE_HINT_KEYWORDS = ('def ', '{', 'class ', 'function ', ';', 'import ')
MAX_TEXT_SENTENCE = 160

class InMemoryAnalysisLLM(AnalysisPort):
    """
    Расширенная реализация:
    - определяет code/text (для code — ожидает путь к ZIP)
    - для кода: распаковывает ZIP → вызывает agent.py → генерирует Corrections
    - для текста: эвристики как раньше
    - сохраняет результат через репозиторий
    """
    def __init__(self, repo: SubmissionRepositoryPort, artificial_delay: float = 1.2):
        self._repo = repo
        self._delay = artificial_delay

    async def dispatch(self, submission_id: int, cmd: SubmitCommand) -> None:
        asyncio.create_task(self._run(submission_id, cmd))

    async def _run(self, submission_id: int, cmd: SubmitCommand):
        await self._repo.mark_processing(submission_id)
        await asyncio.sleep(self._delay)

        answer = cmd.answer  # ← теперь это путь к ZIP-файлу
        worker = self._detect_worker(answer)  # ← можно оставить как есть, или заменить на "CodeWorker" всегда
        corrections: List[Correction] = []
        print(worker)
        if worker == 'CodeWorker':
            corrections, project_structure_pretty, file_contents = await self._analyse_code_with_llm(answer)
        else:
            corrections = self._analyse_text(answer)
        print("from in_memory_analysis_llm corrections")
        print(corrections)
        if not corrections:
            corrections = [Correction(
                id=str(uuid.uuid4()),
                line=1,
                fragment="",
                text="Замечаний не найдено.",
                severity="info",
                category="style",
                step="feedback"
            )]
        print('project_structure_pretty')

        print(type(project_structure_pretty), 'такой тип должен быть в storedsubmission')
        print('file_contents')
        print(type(file_contents))

        await self._repo.save_result_with_structure(
            submission_id, worker, corrections, project_structure_pretty, file_contents
        )
        # await self._repo.save_result(submission_id, worker, corrections)

    # -------- классификатор (можно оставить или всегда возвращать CodeWorker для ZIP)
    def _detect_worker(self, answer: str) -> str:
        # Если answer — путь к файлу, и заканчивается на .zip — точно CodeWorker
        if answer.lower().endswith('.zip'):
            return 'CodeWorker'
        score = 0
        for kw in CODE_HINT_KEYWORDS:
            if kw in answer:
                score += 1
        if re.search(r'\bfor\b|\bwhile\b|\bif\b', answer):
            score += 1
        if re.search(r'[{};=]', answer):
            score += 1
        return 'CodeWorker' if score >= 2 else 'TextWorker'

    # -------- НОВАЯ РЕАЛИЗАЦИЯ: анализ ZIP-архива через LLM агент
    async def _analyse_code_with_llm(self, zip_path: str) -> List[Correction]:
        """
        Принимает путь к ZIP-архиву, распаковывает, вызывает LLM-агент → возвращает список Correction.
        """
        res: List[Correction] = []
        print(zip_path)
        
        # Создаём временную директорию для распаковки
        with tempfile.TemporaryDirectory() as tmp_dir:
            extract_path = os.path.join(tmp_dir, "extracted")
            os.makedirs(extract_path, exist_ok=True)
            print(extract_path)

            try:
                # Распаковываем ZIP
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_path)

                # Собираем структуру проекта и содержимое файлов
                proj_struct, file_contents = parse_project(extract_path)
                project_structure_pretty, file_contents = parse_project_pretty(extract_path)
                proj_struct_str = '\n'.join(proj_struct)

                # Формируем промпт для агента (как в app.py)
                # inp = f"""[PROJECT STRUCTURE]\n{proj_struct_str}"""
                # Но лучше передать и структуру, и содержимое — как в оригинальном промпте agent.py
                user_message_content = f"[PROJECT STRUCTURE]\n{proj_struct_str}\n\n"

                # Опционально: добавить содержимое файлов, если агент умеет с ним работать
                # for fn, content in file_contents.items():
                #     user_message_content += f"[FILE: {fn}]\n{content}\n\n"

                inputs = {
                    "messages": [
                        {"role": "user", "content": user_message_content}
                    ]
                }
                print('step 1: генератор состояний')
                # Запускаем граф агента
                # graph.stream — возвращает генератор состояний
                final_state = None
                for state in graph.stream(inputs, stream_mode="values"):
                    print(state)
                    final_state = state  # берем последнее состояние

                if final_state is None:
                    raise ValueError("Агент не вернул результат")
                print('step 2: последнее сообщение ллм')

                # Извлекаем последнее сообщение
                last_message = final_state["messages"][-1]

                if hasattr(last_message, 'content') and isinstance(last_message.content, str) and last_message.content.strip():
                    try:
                        print('step 3: формируем ответ')

                        # Парсим JSON-ответ от LLM
                        feedback_json: Dict[str, List[Dict[str, Any]]] = json.loads(last_message.content)
                        print("feedback_json")

                        print(feedback_json)

                        json_string = json.dumps(feedback_json, ensure_ascii=False, indent=4)
                        current_directory = os.getcwd()
                        dir_to_save = os.path.join(current_directory, 'generate_yaml')
                        print(f'Результат сохраняется в папку: {dir_to_save}')
                        if not os.path.isdir(dir_to_save):
                            os.mkdir(dir_to_save)
                        with open(f'{dir_to_save}/result.json', 'w', encoding='utf-8') as f:
                            f.write(json_string)

                        # Обрабатываем каждый файл и его комментарии
                        for file_path, comment_data in feedback_json.items():
                            line_no = comment_data.get("line", 1)
                            # Извлекаем фрагмент из file_contents, если файл существует
                            fragment = self._extract_fragment_from_file(file_contents, file_path, line_no)
                            text = comment_data.get("comment", "Без комментария")
                            severity = self._infer_severity(text)
                            category = "style"
                            step = "feedback"

                            res.append(Correction(
                                id=str(uuid.uuid4()),
                                line=line_no,
                                fragment=fragment,
                                text=text,
                                severity=severity,
                                category=category,
                                step=step,
                                file_path=file_path
                            ))

                    except json.JSONDecodeError:
                        print(f"[ERROR] LLM вернул не-JSON: {last_message.content}")
                        res.append(Correction(
                            id=str(uuid.uuid4()),
                            line=1,
                            fragment="",
                            text="Ошибка анализа: LLM вернул некорректный формат.",
                            severity="error",
                            category="performance",
                            step="feedback"
                        ))
                else:
                    # Агент не вернул содержимого — возможно, ошибок нет
                    pass

            except Exception as e:
                print(f"[ERROR] Ошибка при обработке ZIP: {e}")
                res.append(Correction(
                    id=str(uuid.uuid4()),
                    line=1,
                    fragment="",
                    text=f"Ошибка обработки архива: {str(e)}",
                    severity="error",
                    category="performance",
                    step="feedback"
                ))

        print('step 4: возвращаем результат')
        
        return res, project_structure_pretty, file_contents
        # return res

    def _extract_fragment_from_file(self, file_contents: Dict[str, str], file_path: str, line_no: int) -> str:
        """Извлекает фрагмент строки из содержимого файла."""
        content = file_contents.get(file_path, "")
        lines = content.splitlines()
        if 1 <= line_no <= len(lines):
            return lines[line_no - 1].strip()
        return ""

    def _infer_severity(self, comment: str) -> str:
        """Простая эвристика для определения severity по тексту комментария."""
        comment_lower = comment.lower()
        if any(word in comment_lower for word in ["ошибка", "не работает", "критично", "error", "exception"]):
            return "error"
        elif any(word in comment_lower for word in ["предупреждение", "лучше", "рекомендуется", "warning", "consider"]):
            return "warning"
        else:
            return "info"

    # -------- text analysis (оставляем как есть)
    def _analyse_text(self, answer: str) -> List[Correction]:
        res: List[Correction] = []
        lines = answer.splitlines()
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            if not stripped:
                continue
            if len(stripped) > MAX_TEXT_SENTENCE:
                res.append(Correction(
                    id=str(uuid.uuid4()),
                    line=i,
                    fragment=stripped[:70] + '...' if len(stripped) > 70 else stripped,
                    text="Слишком длинное предложение — разделите на 2–3 более коротких.",
                    severity="warning",
                    category="style",
                    step="rephrase"
                ))
            if stripped.lower().count('очень') > 1:
                res.append(Correction(
                    id=str(uuid.uuid4()),
                    line=i,
                    fragment=stripped,
                    text="Повтор слова 'очень' — уберите лишние для большей выразительности.",
                    severity="info",
                    category="grammar",
                    step="feedback"
                ))
            if re.search(r'\bтипа\b|\bкак бы\b', stripped.lower()):
                res.append(Correction(
                    id=str(uuid.uuid4()),
                    line=i,
                    fragment=stripped,
                    text="Разговорные слова 'типа', 'как бы' сделают текст менее формальным.",
                    severity="info",
                    category="style",
                    step="improve"
                ))
        return res