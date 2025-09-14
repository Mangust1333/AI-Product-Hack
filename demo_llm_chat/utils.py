import os
import sys

def build_project_tree_and_read_files(root_path):
    """
    Обходит проект, строит дерево и собирает содержимое всех файлов.

    Args:
        root_path (str): Путь к корню проекта.

    Returns:
        tuple: (tree_str, file_contents_dict)
    """
    tree_lines = []
    file_contents = {}

    # Исключаем ненужные директории и файлы
    exclude_dirs = {'.git', '__pycache__', 'node_modules', '.vscode', '.idea', 'images', 'fonts', '.ipynb_checkpoints'}
    exclude_files = {'.DS_Store', 'Thumbs.db', 'variables.css'}

    def is_text_file(filepath):
        """Проверяет, является ли файл текстовым и читаемым."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                f.read(1024)  # попробуем прочитать часть
            return True
        except:
            return False

    for dirpath, dirnames, filenames in os.walk(root_path):
        # Фильтруем директории
        dirnames[:] = [d for d in dirnames if d not in exclude_dirs]

        # Получаем относительный путь от корня
        rel_dirpath = os.path.relpath(dirpath, root_path)

        # Определяем уровень вложенности для отступов
        level = rel_dirpath.count(os.sep)
        indent = "  " * level

        # Добавляем текущую директорию
        if level == 0:
            tree_lines.append(".")
        else:
            dir_name = os.path.basename(rel_dirpath)
            tree_lines.append(f"{indent}├── {dir_name}/")

        # Обрабатываем файлы
        for filename in sorted(filenames):
            if filename in exclude_files:
                continue

            filepath = os.path.join(dirpath, filename)
            rel_filepath = os.path.relpath(filepath, root_path)

            # Добавляем файл в дерево
            file_indent = "  " * (level + 1)
            tree_lines.append(f"{file_indent}├── {filename}")

            # Пытаемся прочитать содержимое, если это текстовый файл
            if is_text_file(filepath):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                    file_contents[rel_filepath] = content
                except Exception as e:
                    print(f"⚠️ Не удалось прочитать {rel_filepath}: {e}")
            else:
                continue
                file_contents[rel_filepath] = f"[Бинарный или неподдерживаемый файл, размер: {os.path.getsize(filepath)} байт]"

    tree_str = "\n".join(tree_lines)
    return tree_str, file_contents
