import os
import random
from PIL import ImageFont
from config import FONTS_DIR

class FontPool:
    """字体池管理，自动扫描并加载字体"""
    def __init__(self, fonts_dir=FONTS_DIR):
        self.fonts_dir = fonts_dir
        self.supported_extensions = ('.ttf', '.otf', '.ttc')
        self.font_files = self._scan_fonts()
        
    def _scan_fonts(self):
        """扫描字体目录中的所有支持格式的字体"""
        if not os.path.exists(self.fonts_dir):
            os.makedirs(self.fonts_dir)
            return []
        
        fonts = [
            os.path.join(self.fonts_dir, f) 
            for f in os.listdir(self.fonts_dir) 
            if f.lower().endswith(self.supported_extensions)
        ]
        return fonts

    def get_font(self, font_name=None, size=40):
        """获取 ImageFont 实例，支持按名称加载或随机加载"""
        # 如果指定了字体名称，则尝试加载
        if font_name and font_name != "随机字体":
            font_path = os.path.join(self.fonts_dir, font_name)
            if os.path.exists(font_path):
                try:
                    return ImageFont.truetype(font_path, size)
                except Exception as e:
                    print(f"Error loading specified font {font_path}: {e}. Falling back to a random font.")
        
        # 如果没有指定字体、指定字体不存在或加载失败，则随机选择一个
        return self.get_random_font(size)

    def get_random_font(self, size=40):
        """随机获取一个 ImageFont 实例"""
        if not self.font_files:
            return ImageFont.load_default()
        
        font_path = random.choice(self.font_files)
        try:
            return ImageFont.truetype(font_path, size)
        except Exception as e:
            print(f"Error loading random font {font_path}: {e}")
            return ImageFont.load_default()

    def get_random_font_size(self, min_size=30, max_size=60):
        """随机获取字体大小"""
        return random.randint(min_size, max_size)
