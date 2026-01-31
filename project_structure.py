import os
from pathlib import Path

def print_tree(directory, ignore_dirs=None):
    if ignore_dirs is None:
        ignore_dirs = {'.git', '__pycache__', '.vscode', 'venv', '.venv', 'env', 'node_modules', '.DS_Store', 'race', '.pytest_cache', 'lib', 'fastf1_cache'}

    print(f"📂 Project Structure: {directory}")
    
    for root, dirs, files in os.walk(directory):
        # Filter out ignored directories to prevent walking into them
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        
        level = root.replace(str(directory), '').count(os.sep)
        indent = '│   ' * level
        print(f"{indent}├── 📁 {os.path.basename(root)}/")
        
        subindent = '│   ' * (level + 1)
        for f in files:
            print(f"{subindent}├── {f}")

if __name__ == "__main__":
    # Uses the folder where this script is located
    current_path = Path(__file__).parent
    print_tree(current_path)