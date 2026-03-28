# core/repo_reader.py

import os
import git

class RepoReader:
    def __init__(self):
        self.ignored_patterns = [
            '.git',
            'node_modules',
            '__pycache__',
            '.DS_Store',
            '*.pyc',
            '*.log',
            '*.swp',
            'venv',
            '.env',
            '*.db'
        ]

    def _is_ignored(self, path):
        for pattern in self.ignored_patterns:
            if pattern.startswith('*') and path.endswith(pattern[1:]):
                return True
            if pattern == os.path.basename(path):
                return True
        return False

    def read_repo(self, repo_path):
        repo_content = {}
        if not os.path.exists(repo_path):
            print(f"Path {repo_path} does not exist.")
            return repo_content

        if os.path.isdir(repo_path):
            for root, dirs, files in os.walk(repo_path):
                # Modify dirs in-place to skip ignored directories
                dirs[:] = [d for d in dirs if not self._is_ignored(os.path.join(root, d))]
                for file in files:
                    file_path = os.path.join(root, file)
                    if not self._is_ignored(file_path):
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                relative_path = os.path.relpath(file_path, repo_path)
                                repo_content[relative_path] = f.read()
                        except Exception as e:
                            print(f"Could not read file {file_path}: {e}")
        return repo_content
