from models import  Correction
from typing import List


class AnalysisService:
    """Бизнес-логика анализа текста или кода"""
    def analyze_code(self, code: str, criteria: dict) -> List[Correction]:
        # Здесь будет интеграция с линтерами/LLM
        return []

    def analyze_text(self, text: str, criteria: dict) -> List[Correction]:
        # Здесь будет интеграция с LLM для текста
        return []