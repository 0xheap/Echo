import os
import shutil
from tools_logic import (
    read_file, write_file, replace_in_file, insert_lines,
    list_directory, search_in_files, get_file_info
)

def test_all():
    print("Testing file editing skills...")
    test_dir = "test_workspace"
    test_file = f"{test_dir}/test_file.txt"
    
    # Setup
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    os.makedirs(test_dir, exist_ok=True)
    
    # 1. write_file
    print("\n--- Testing write_file ---")
    res = write_file(test_file, "Line 1\nLine 2\nLine 3\n")
    print(res)
    assert "Successfully" in res
    
    # 2. read_file
    print("\n--- Testing read_file ---")
    content = read_file(test_file)
    print("Read content:", repr(content))
    assert "Line 1" in content
    
    # 3. replace_in_file
    print("\n--- Testing replace_in_file ---")
    res = replace_in_file(test_file, "Line 2", "Replaced Line 2")
    print(res)
    assert "Successfully replaced 1" in res
    
    # 4. insert_lines
    print("\n--- Testing insert_lines ---")
    res = insert_lines(test_file, 2, "Inserted Line 1.5")
    print(res)
    assert "Successfully inserted" in res
    
    print("Content after edits:")
    print(repr(read_file(test_file)))
    
    # 5. list_directory
    print("\n--- Testing list_directory ---")
    res = list_directory(test_dir)
    print(res)
    assert "test_file.txt" in res
    
    # 6. search_in_files
    print("\n--- Testing search_in_files ---")
    res = search_in_files("Replaced", test_dir)
    print(res)
    assert "Replaced Line 2" in res
    
    # 7. get_file_info
    print("\n--- Testing get_file_info ---")
    res = get_file_info(test_file)
    print(res)
    assert "Lines: 4" in res
    
    # Teardown
    shutil.rmtree(test_dir)
    print("\nAll tests passed successfully.")

if __name__ == "__main__":
    test_all()
