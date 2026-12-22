import os
from dotenv import load_dotenv

# 自动定位项目根目录（jd-match-agent/）
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 加载项目根目录下的 .env
load_dotenv(os.path.join(BASE_DIR, ".env"))

# 大模型配置
API_KEY = os.getenv("API_KEY")
BASE_URL = "https://api.deepseek.com"
MODEL_NAME = "deepseek-chat"
MAX_STEPS = 8

# 数据路径配置
DATA_DIR = os.path.join(BASE_DIR, "data")
CHROMA_DB_DIR = os.path.join(DATA_DIR, "chroma_db")
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")

# 确保上传目录存在
os.makedirs(UPLOAD_DIR, exist_ok=True)