import os
import random
from PIL import Image
from config import STICKERS_DIR

class StickerEngine:
    """贴纸引擎，负责加载、随机变换并粘贴 PNG 贴纸"""
    def __init__(self, image, stickers_dir=STICKERS_DIR):
        self.image = image
        self.stickers_dir = stickers_dir
        self.width, self.height = image.size
        self.supported_extensions = ('.png',)
        self.sticker_files = self._scan_stickers()

    def _scan_stickers(self):
        """扫描贴纸目录"""
        if not os.path.exists(self.stickers_dir):
            os.makedirs(self.stickers_dir)
            return []
        
        return [
            os.path.join(self.stickers_dir, f) 
            for f in os.listdir(self.stickers_dir) 
            if f.lower().endswith(self.supported_extensions)
        ]

    def add_random_stickers(self, density=5):
        """随机添加指定数量的贴纸"""
        if not self.sticker_files:
            return
            
        for _ in range(density):
            sticker_path = random.choice(self.sticker_files)
            try:
                sticker = Image.open(sticker_path).convert("RGBA")
                
                # 随机缩放
                scale = random.uniform(0.15, 0.4)
                new_size = (int(sticker.width * scale), int(sticker.height * scale))
                sticker = sticker.resize(new_size, Image.Resampling.LANCZOS)
                
                # 随机旋转
                angle = random.uniform(-45, 45)
                sticker = sticker.rotate(angle, resample=Image.BICUBIC, expand=True)
                
                # 随机位置
                x = random.randint(0, self.width - sticker.width)
                y = random.randint(0, self.height - sticker.height)
                
                # 粘贴 (使用贴纸自身的 alpha 通道作为 mask)
                self.image.paste(sticker, (x, y), sticker)
            except Exception as e:
                print(f"Error adding sticker {sticker_path}: {e}")

    def add_sticker_at(self, sticker_path, position, scale=1.0, rotation=0):
        """在指定位置添加指定贴纸"""
        try:
            sticker = Image.open(sticker_path).convert("RGBA")
            new_size = (int(sticker.width * scale), int(sticker.height * scale))
            sticker = sticker.resize(new_size, Image.Resampling.LANCZOS)
            sticker = sticker.rotate(rotation, resample=Image.BICUBIC, expand=True)
            self.image.paste(sticker, position, sticker)
        except Exception as e:
            print(f"Error adding sticker {sticker_path}: {e}")
