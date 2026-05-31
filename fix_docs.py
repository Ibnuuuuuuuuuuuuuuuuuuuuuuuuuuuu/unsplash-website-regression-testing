import os
import glob

for filepath in glob.glob('tests/*.py'):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if r'\"\"\"' in content:
        print(f'Fixing {filepath}')
        new_content = content.replace(r'\"\"\"', '\"\"\"')
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
