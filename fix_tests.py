import os
import glob

source_dir = r"C:\Users\mhmmd\.gemini\antigravity\scratch\unsplash-regression-test\tests"
target_dir = r"C:\Users\mhmmd\Documents\unsplash-regression-test\tests"

for filepath in glob.glob(os.path.join(source_dir, '*.py')):
    filename = os.path.basename(filepath)
    target_path = os.path.join(target_dir, filename)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace imports
    content = content.replace("from webdriver_manager.chrome import ChromeDriverManager\n", "")
    content = content.replace("from selenium.webdriver.chrome.service import Service\n", "")
    
    # Replace driver init in tests
    content = content.replace("self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))", "self.driver = webdriver.Chrome()")
    
    # Replace in conftest.py
    content = content.replace("service = Service(ChromeDriverManager().install())\n    driver = webdriver.Chrome(service=service, options=chrome_options)", "driver = webdriver.Chrome(options=chrome_options)")
    
    with open(target_path, 'w', encoding='utf-8') as f:
        f.write(content)

print("Tests restored and fixed successfully!")
