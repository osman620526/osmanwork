from pathlib import Path

# 專案根目錄
PROJECT_NAME = ""

# 需要建立的資料夾
directories = [
   "",
   "app",
   "templates",
   "static",
   "static/css",
   "static/js",
   "data",
   "tests",
   "migrations",
]

# 需要建立的空白檔案
files = [
   "app.py",
   "config.py",
   "requirements.txt",
   "README.md",

   "app/__init__.py",
   "app/models.py",
   "app/routes.py",
   "app/services.py",
   "app/exam.py",
   "app/utils.py",

   "templates/base.html",
   "templates/index.html",
   "templates/exam.html",
   "templates/result.html",

   "static/css/.gitkeep",
   "static/js/.gitkeep",

   "data/questions.json",
]

root = Path(PROJECT_NAME)

# 建立資料夾
for directory in directories:
   path = root / directory
   path.mkdir(parents=True, exist_ok=True)

# 建立檔案
for file in files:
   filepath = root / file
   filepath.parent.mkdir(parents=True, exist_ok=True)

   if not filepath.exists():
       filepath.touch()
       print(f"Created: {filepath}")
   else:
       print(f"Exists : {filepath}")

print("\nProject structure created successfully!")
