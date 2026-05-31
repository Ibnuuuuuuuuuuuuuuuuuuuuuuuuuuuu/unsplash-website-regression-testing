import glob
import os

target_string = 'lambda d: d.execute_script("return document.readyState") == "complete"'
replacement_string = 'lambda d: d.execute_script("return document.readyState") in ("complete", "interactive")'

for filepath in glob.glob('tests/*.py'):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if target_string in content:
        print(f'Patching {filepath}')
        new_content = content.replace(target_string, replacement_string)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
