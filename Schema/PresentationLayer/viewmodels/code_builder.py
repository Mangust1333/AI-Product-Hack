from typing import List, Dict
from ..dto.dto import OutputJSON, CorrectionDTO

class LineVM(dict):
    # line_no, text, corrections[]
    pass

def build_code_lines(output: OutputJSON) -> List[LineVM]:
    """
    Создаёт массив строк с привязанными исправлениями.
    """
    raw = output.OriginalAnswer or ""
    lines = raw.splitlines() or [""]
    corrections_by_line: Dict[int, list[CorrectionDTO]] = {}
    for c in output.Corrections:
        corrections_by_line.setdefault(c.InputFragment.Line, []).append(c)
    result: List[LineVM] = []
    for idx, text in enumerate(lines, 1):
        result.append(LineVM(
            line_no=idx,
            text=text if text.strip() != "" else " ",
            corrections=corrections_by_line.get(idx, [])
        ))
    return result



def build_project_code(result: OutputJSON) -> Dict[str, List[LineVM]]:
    vm_lines = {}
    
    for file, raw in result.FileContents.items():
        lines = raw.splitlines() or [""]
        corrections_by_line: Dict[int, list[CorrectionDTO]] = {}
        
        for c in result.Corrections:
            corr_file_path = c.FilePath
            start_path_idx = corr_file_path.find('extracted')
            match_path = corr_file_path[start_path_idx:].replace('extracted/', '')
            if match_path == file:
                corrections_by_line.setdefault(c.InputFragment.Line, []).append(c)
        for idx, text in enumerate(lines, 1):
            if file not in vm_lines.keys():
                vm_lines[file] = []
            vm_lines[file].append(LineVM(
                line_no=idx,
                text=text if text.strip() != "" else " ",
                corrections=corrections_by_line.get(idx, [])
            ))
    return vm_lines


def build_project_code(result: OutputJSON) -> Dict[str, List[LineVM]]:
    vm_lines = {}
    
    for file, raw in result.FileContents.items():
        lines = raw.splitlines() or [""]
        corrections_by_line: Dict[int, list[CorrectionDTO]] = {}
        
        for c in result.Corrections:
            corr_file_path = c.FilePath
            start_path_idx = corr_file_path.find('extracted')
            match_path = corr_file_path[start_path_idx:].replace('extracted/', '')
            if match_path == file:
                corrections_by_line.setdefault(c.InputFragment.Line + 1, []).append(c)
        for idx, text in enumerate(lines, 1):
            if file not in vm_lines.keys():
                vm_lines[file] = []
            corr = corrections_by_line.get(idx, [])
            vm_lines[file].append(LineVM(
                line_no=idx,
                text=text if text.strip() != "" else " ",
                corrections= corr[-1] if len(corr) > 1 else corr
            ))
    return vm_lines


