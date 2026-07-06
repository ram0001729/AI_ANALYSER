import os
import tempfile
import subprocess
from typing import List, Dict

class GitHubService:
    @staticmethod
    def clone_repository(github_url: str) -> str:
        """
        Clones a GitHub repository to a temporary directory and returns the path.
        """
        # Create a temporary directory
        temp_dir = tempfile.mkdtemp(prefix="hypatia_repo_")
        
        try:
            # Run git clone
            subprocess.run(
                ["git", "clone", "--depth", "1", github_url, temp_dir],
                check=True,
                capture_output=True,
                text=True
            )
            return temp_dir
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to clone repository: {e.stderr}")

    @staticmethod
    def read_files(repo_path: str, supported_extensions: List[str] = None) -> Dict[str, str]:
        """
        Reads all relevant files from the cloned repository.
        """
        if supported_extensions is None:
            supported_extensions = [".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go"]
            
        files_data = {}
        for root, _, files in os.walk(repo_path):
            # Skip hidden directories like .git
            if '.git' in root:
                continue
                
            for file in files:
                ext = os.path.splitext(file)[1]
                if ext in supported_extensions:
                    file_path = os.path.join(root, file)
                    relative_path = os.path.relpath(file_path, repo_path)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            files_data[relative_path] = f.read()
                    except UnicodeDecodeError:
                        # Skip binary files that masquerade with known extensions
                        continue
                        
        return files_data

github_service = GitHubService()
