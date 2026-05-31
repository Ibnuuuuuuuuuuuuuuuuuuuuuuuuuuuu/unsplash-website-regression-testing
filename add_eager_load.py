import os
import glob
import re

for filepath in glob.glob('tests/*.py'):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if 'self.driver = webdriver.Chrome()' in content:
        print(f'Patching {filepath}')
        replacement = """        options = webdriver.ChromeOptions()
        options.page_load_strategy = 'eager'
        self.driver = webdriver.Chrome(options=options)"""
        new_content = content.replace('        self.driver = webdriver.Chrome()', replacement)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
