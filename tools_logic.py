import subprocess
import operator
import os
import re
import ast
import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile
import pexpect

# 1. Math Function using 'operator' module
def math_operation(numbers, operation_symbol):
    """
    Performs math on a list of numbers.
    Example: math_operation([10, 5], "+") -> 15
    """
    # Map symbols to actual operator functions
    ops = {
        "+": operator.add,
        "-": operator.sub,
        "*": operator.mul,
        "/": operator.truediv
    }
    
    if not numbers:
        return 0
    
    op_func = ops.get(operation_symbol)
    if not op_func:
        return "Error: Invalid operation symbol"

    # Start with the first number, then apply the operation to the rest
    result = numbers[0]
    for num in numbers[1:]:
        result = op_func(result, num)
    
    return result

# 2. Execute Function using 'subprocess'
def execute_command(cmd):
    """
    Runs a shell command and returns the text output.
    """
    try:
        # 'check=True' raises an error if the command fails
        # 'capture_output=True' grabs the text the command prints
        # 'text=True' returns a string instead of raw bytes
        process = subprocess.run(
            cmd, 
            shell=True, 
            capture_output=True, 
            text=True, 
            timeout=10 # Safety timeout
        )
        
        if process.returncode == 0:
            out = process.stdout.strip()
            return out if out else f"Command '{cmd}' completed successfully with no output."
        else:
            return f"Error: {process.stderr.strip()}"
            
    except Exception as e:
        return f"Execution failed: {str(e)}"

# 3. Your "One from the mind" Function
def get_user_info(user_id, include_private_data=False):
    """
    Mock database lookup.
    """
    mock_db = {
        "user_123": {"name": "Alice", "email": "alice@example.com", "role": "Admin"},
        "user_456": {"name": "Bob", "email": "bob@example.com", "role": "User"}
    }
    
    user = mock_db.get(user_id, "User not found")
    if isinstance(user, dict) and not include_private_data:
        return {k: v for k, v in user.items() if k != "email"}
    
    return user

# 4. File Editing Skills
def read_file(filepath: str, start_line: int | None = None, end_line: int | None = None) -> str:
    """
    Reads the content of a file, optionally restricting it to specific lines (1-indexed).
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        if start_line is not None or end_line is not None:
            start_idx = max(0, start_line - 1) if start_line is not None else 0
            end_idx = end_line if end_line is not None else len(lines)
            lines = lines[start_idx:end_idx]
            
        return "".join(lines)
    except Exception as e:
        return f"Error reading file: {str(e)}"

def write_file(filepath: str, content: str, overwrite: bool = False) -> str:
    """
    Writes new content to a file. Option to overwrite if it already exists.
    """
    path = Path(filepath)
    if path.exists() and not overwrite:
        return "Error: File already exists and overwrite is False."
    
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully wrote to {filepath}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

def replace_in_file(filepath: str, target_content: str, replacement_content: str, allow_multiple: bool = False) -> str:
    """
    Surgically replaces an exact string match in a file with new content.
    Fails if the exact string is not found or multiple are found when allow_multiple=False.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        occurrences = content.count(target_content)
        if occurrences == 0:
            return "Error: target_content not found in file."
        if occurrences > 1 and not allow_multiple:
            return f"Error: Found {occurrences} occurrences of target_content, but allow_multiple is False."
            
        new_content = content.replace(target_content, replacement_content)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
            
        return f"Successfully replaced {occurrences} occurrence(s) in {filepath}"
    except Exception as e:
        return f"Error replacing in file: {str(e)}"

def insert_lines(filepath: str, line_number: int, new_lines: str) -> str:
    """
    Inserts lines into a file at a specific 1-indexed line number.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        idx = max(0, line_number - 1)
        # Ensure new_lines ends with a newline if it doesn't already
        if not new_lines.endswith('\n'):
            new_lines += '\n'
            
        lines.insert(idx, new_lines)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(lines)
            
        return f"Successfully inserted lines at line {line_number} in {filepath}"
    except Exception as e:
        return f"Error inserting lines: {str(e)}"

def list_directory(dir_path: str) -> str:
    """
    Lists files and directories within a given path.
    """
    try:
        path = Path(dir_path)
        if not path.is_dir():
            return f"Error: {dir_path} is not a valid directory."
            
        entries = []
        for entry in path.iterdir():
            size = entry.stat().st_size if entry.is_file() else "<DIR>"
            entries.append(f"{entry.name} - {size}")
            
        if not entries:
            return "Directory is empty."
            
        return "\n".join(entries)
    except Exception as e:
        return f"Error listing directory: {str(e)}"

def search_in_files(query: str, search_path: str, is_regex: bool = False) -> str:
    """
    Recursively searches for a specified query (text or regex) in a directory or file.
    """
    try:
        path = Path(search_path)
        if not path.exists():
            return f"Error: Path {search_path} does not exist."
            
        results = []
        pattern = re.compile(query) if is_regex else None
        
        def search_file(fpath):
            try:
                with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                    for i, line in enumerate(f, 1):
                        match = False
                        if is_regex and pattern is not None and pattern.search(line):
                            match = True
                        elif not is_regex and query in line:
                            match = True
                            
                        if match:
                            results.append(f"{fpath}:{i}: {line.strip()}")
            except Exception:
                pass # skip unreadable files
                
        if path.is_file():
            search_file(path)
        else:
            for filepath in path.rglob('*'):
                if filepath.is_file():
                    search_file(filepath)
                    
        if not results:
            return "No matches found."
            
        # Limit results to avoid massive outputs
        if len(results) > 100:
            return "\n".join(results[:100]) + f"\n... and {len(results)-100} more matches."
        return "\n".join(results)
    except Exception as e:
        return f"Error searching files: {str(e)}"

def get_file_info(filepath: str) -> str:
    """
    Returns metadata about a file, including size and line count.
    """
    try:
        path = Path(filepath)
        if not path.is_file():
            return f"Error: {filepath} is not a valid file."
            
        size = path.stat().st_size
        line_count = 0
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                line_count = sum(1 for _ in f)
        except Exception:
            line_count = "Unknown (binary or unreadable)"
            
        return f"File: {filepath}\nSize: {size} bytes\nLines: {line_count}"
    except Exception as e:
        return f"Error getting file info: {str(e)}"

# 5. Web & Knowledge Gathering
def fetch_webpage(url: str) -> str:
    """
    Downloads and extracts text from a URL using requests and BeautifulSoup.
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.extract()
            
        text = soup.get_text(separator=' ', strip=True)
        # return the first 4000 chars to avoid overloading context
        return text[:4000] + ("..." if len(text) > 4000 else "")
    except Exception as e:
        return f"Error fetching webpage: {str(e)}"

def search_web(query: str, max_results: int = 5) -> str:
    """
    Searches DuckDuckGo and returns summaries of the top results.
    """
    try:
        # DDGS().text() returns a generator of dicts
        results = []
        with DDGS() as ddgs:
            for i, r in enumerate(ddgs.text(query)):
                if i >= max_results:
                    break
                results.append(f"Title: {r.get('title')}\nURL: {r.get('href')}\nSnippet: {r.get('body')}\n---")
                
        if not results:
            return "No results found."
        return "\n".join(results)
    except Exception as e:
        return f"Error searching web: {str(e)}"

# 6. Code Safety & Validation
def check_python_syntax(filepath: str) -> str:
    """
    Parses a python file to check for syntax errors.
    Returns 'Syntax OK' if it parses, otherwise the syntax error traceback.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            source = f.read()
        ast.parse(source, filename=filepath)
        return "Syntax OK"
    except SyntaxError as e:
        return f"SyntaxError in {filepath} at line {e.lineno}: {e.msg}\n{e.text}"
    except Exception as e:
        return f"Error reading or parsing file: {str(e)}"

# 7. Git Management
def git_manager(action: str, repo_path: str = ".", args: str = "") -> str:
    """
    Executes standard safe Git commands (status, diff, log, commit, add, branch, checkout).
    """
    allowed_actions = {"status", "diff", "log", "commit", "add", "branch", "checkout"}
    if action not in allowed_actions:
        return f"Error: Git action '{action}' is not allowed or supported by this tool."
        
    try:
        path = Path(repo_path).resolve()
        if not path.exists() or not path.is_dir():
            return f"Error: '{repo_path}' is not a valid directory."
            
        # Basic safeguard
        if "rm" in args or "reset" in args or "push" in args or "pull" in args:
             return "Error: Destructive or network Git commands are not supported via this tool for safety."

        cmd = f"git {action} {args}".strip()
        process = subprocess.run(
            cmd,
            shell=True,
            cwd=str(path),
            capture_output=True,
            text=True,
            timeout=15
        )
        
        if process.returncode == 0:
            out = process.stdout.strip()
            return out if out else f"Git command '{cmd}' completed successfully with no output."
        else:
            return f"Git Error: {process.stderr.strip()}"
            
    except Exception as e:
        return f"Git execution failed: {str(e)}"

# 8. Advanced Web Scraping & Interaction
def fetch_webpage_dynamic(url: str, headless: bool = True, wait_time: int = 2) -> str:
    """
    Uses Playwright to open a browser, load the page, wait for JavaScript execution,
    and extract the text content. Useful for modern SPAs.
    """
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            page = browser.new_page()
            
            # Navigate to the URL
            page.goto(url, wait_until="networkidle", timeout=15000)
            
            # Wait a little longer for any dynamic text to render
            page.wait_for_timeout(wait_time * 1000)
            
            # Extract readable text from the body
            # We can use javascript evaluation to pull out innerText cleanly
            text = page.evaluate("document.body.innerText")
            
            browser.close()
            
            if not text:
                return "Page loaded but no text found."
                
            # Limit arbitrary large outputs
            return text[:5000] + ("..." if len(text) > 5000 else "")
            
    except Exception as e:
        return f"Error fetching dynamic webpage: {str(e)}"

# 9. Multi-File Patching (Unified Diff)
def apply_patch(patch_content: str, base_dir: str = ".") -> str:
    """
    Applies a standard unified diff patch to the filesystem.
    This allows modifying multiple files or multiple non-consecutive lines at once safely.
    """
    try:
        path = Path(base_dir).resolve()
        if not path.exists() or not path.is_dir():
            return f"Error: Base directory '{base_dir}' is invalid."
            
        # Write the patch to a temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.patch', delete=False, encoding='utf-8') as tmp:
            tmp.write(patch_content)
            tmp_path = tmp.name
            
        # Try applying with git apply first (handles new files/deletions well)
        cmd = f"git apply {tmp_path}"
        process = subprocess.run(
            cmd,
            shell=True,
            cwd=str(path),
            capture_output=True,
            text=True
        )
        
        # If git apply fails (maybe not a git repo), fallback to standard 'patch' command
        if process.returncode != 0:
            cmd_fallback = f"patch -p1 < {tmp_path}"
            process_fallback = subprocess.run(
                cmd_fallback,
                shell=True,
                cwd=str(path),
                capture_output=True,
                text=True
            )
            
            os.remove(tmp_path)
            
            if process_fallback.returncode != 0:
                err = process_fallback.stderr.strip() or process_fallback.stdout.strip()
                return f"Patch failed to apply:\n{err}\n\nGit apply error was: {process.stderr.strip()}"
            return f"Patch applied successfully using 'patch' command:\n{process_fallback.stdout.strip()}"
            
        os.remove(tmp_path)
        return "Patch applied successfully using 'git apply'."
        
    except Exception as e:
        return f"Error applying patch: {str(e)}"

# 10. Code Structural Intelligence
def get_file_structure(filepath: str) -> str:
    """
    Parses a python file and returns its structure (classes, functions, and docstrings)
    without reading the entire file content. Useful for getting the \"skeleton\" of a file.
    """
    try:
        path = Path(filepath).resolve()
        if not path.is_file():
            return f"Error: '{filepath}' is not a valid file."
            
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            source = f.read()
            
        try:
            tree = ast.parse(source, filename=filepath)
        except SyntaxError as e:
            return f"SyntaxError preventing structure analysis in {filepath} at line {e.lineno}: {e.msg}"
            
        structure = []
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                docstring = ast.get_docstring(node)
                doc_str = f"  \"\"\"{docstring}\"\"\"\n" if docstring else ""
                structure.append(f"class {node.name}(...):\n{doc_str}")
                
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) or isinstance(item, ast.AsyncFunctionDef):
                        func_doc = ast.get_docstring(item)
                        fdoc_str = f"    \"\"\"{func_doc}\"\"\"\n" if func_doc else ""
                        prefix = "async " if isinstance(item, ast.AsyncFunctionDef) else ""
                        structure.append(f"  {prefix}def {item.name}(...):\n{fdoc_str}")
                        
            elif isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
                docstring = ast.get_docstring(node)
                doc_str = f"  \"\"\"{docstring}\"\"\"\n" if docstring else ""
                prefix = "async " if isinstance(node, ast.AsyncFunctionDef) else ""
                structure.append(f"{prefix}def {node.name}(...):\n{doc_str}")
                
        if not structure:
            return "No classes or functions found in file."
            
        return "\n".join(structure)
    except Exception as e:
        return f"Error analyzing file structure: {str(e)}"

# 11. Interactive Terminal Session
def execute_interactive_command(cmd: str, expected_prompts: list, responses: list, timeout: int = 5) -> str:
    """
    Spawns a command in a pseudoterminal (PTY) and automatically provides responses
    when it sees expected prompts. Useful for commands that ask [y/N] or require passwords.
    expected_prompts and responses must be lists of equal length.
    """
    if len(expected_prompts) != len(responses):
        return "Error: expected_prompts and responses must have the same length."
        
    try:
        # spawn the process
        child = pexpect.spawn(cmd, encoding='utf-8', timeout=timeout)
        output = []
        
        for prompt, response in zip(expected_prompts, responses):
            # Wait for the prompt
            idx = child.expect([prompt, pexpect.EOF, pexpect.TIMEOUT])
            output.append(child.before)
            
            if idx == 0:
                # We saw the prompt, send the response
                 output.append(child.match.group(0)) # Add the matched prompt to output
                 child.sendline(response)
            elif idx == 1:
                return f"Process ended unexpectedly before seeing '{prompt}'.\nOutput so far:\n{''.join(output)}"
            elif idx == 2:
                return f"Timed out waiting for '{prompt}'.\nOutput so far:\n{''.join(output)}"
                
        # Wait for the process to finish
        child.expect(pexpect.EOF)
        output.append(child.before)
        child.close()
        
        full_output = "".join([o for o in output if o])
        
        if child.exitstatus == 0:
            return f"Interactive command completed successfully:\n{full_output}"
        else:
            return f"Interactive command failed (Exit {child.exitstatus}):\n{full_output}"
            
    except Exception as e:
        return f"Error executing interactive command: {str(e)}"
