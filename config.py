import os

# 基础路径配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONTS_DIR = os.path.join(BASE_DIR, "fonts")
STICKERS_DIR = os.path.join(BASE_DIR, "stickers")
BACKGROUNDS_DIR = os.path.join(BASE_DIR, "backgrounds")
STYLES_DIR = os.path.join(BASE_DIR, "styles")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

# 确保输出目录存在
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# 图片默认参数
DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 1024

# AI 增强配置
SD_API_URL = "http://127.0.0.1:7860/sdapi/v1/img2img"

# 默认风格
DEFAULT_STYLE = "minimal.json"
