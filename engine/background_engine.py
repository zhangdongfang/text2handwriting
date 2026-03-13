import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from config import BACKGROUNDS_DIR

class BackgroundEngine:
    """背景生成与加载引擎"""
    def __init__(self, backgrounds_dir=BACKGROUNDS_DIR):
        self.backgrounds_dir = backgrounds_dir
        self.supported_extensions = ('.png', '.jpg', '.jpeg', '.bmp')

    def generate(self, style="noise", size=(1024, 1024), custom_color=None):
        """根据风格生成背景"""
        if style == "solid":
            return self.get_solid_background(size, color=custom_color if custom_color else (255, 255, 255))
        elif style == "gradient":
            return self.get_gradient_background(size)
        elif style == "image":
            return self.get_random_image_background(size)
        elif style == "transparent":
            return Image.new("RGBA", size, (255, 255, 255, 0))
        elif style == "white":
            return self.get_solid_background(size, color=(255, 255, 255))
        else: # 默认是 noise
            return self.get_noise_paper_background(size, color=custom_color if custom_color else (250, 248, 240))

    def get_solid_background(self, size=(1024, 1024), color=(255, 255, 255)):
        """纯色背景"""
        return Image.new("RGB", size, color)

    def get_gradient_background(self, size=(1024, 1024), color1=None, color2=None):
        """渐变色背景"""
        if color1 is None:
            color1 = (random.randint(230, 255), random.randint(230, 255), random.randint(230, 255))
        if color2 is None:
            color2 = (random.randint(200, 255), random.randint(200, 255), random.randint(200, 255))
        
        base = Image.new('RGB', size, color1)
        top = Image.new('RGB', size, color2)
        mask = Image.new('L', size)
        mask_data = []
        for y in range(size[1]):
            mask_data.extend([int(255 * (y / size[1]))] * size[0])
        mask.putdata(mask_data)
        base.paste(top, (0, 0), mask)
        return base

    def get_noise_paper_background(self, size=(1024, 1024), color=(250, 248, 240)):
        """带有噪声的纸张质感背景"""
        # 基础颜色
        img = Image.new("RGB", size, color)
        
        # 添加细微噪声
        np_img = np.array(img, dtype=np.float32)
        noise = np.random.normal(0, 5, (size[1], size[0], 3))
        np_img = np.clip(np_img + noise, 0, 255).astype(np.uint8)
        
        # 稍微模糊
        img = Image.fromarray(np_img).filter(ImageFilter.GaussianBlur(radius=0.5))
        return img

    def get_random_image_background(self, size=(1024, 1024)):
        """从背景目录随机读取图片"""
        if not os.path.exists(self.backgrounds_dir):
            return self.get_noise_paper_background(size)
        
        bg_files = [
            os.path.join(self.backgrounds_dir, f) 
            for f in os.listdir(self.backgrounds_dir) 
            if f.lower().endswith(self.supported_extensions)
        ]
        
        if not bg_files:
            return self.get_noise_paper_background(size)
            
        bg_path = random.choice(bg_files)
        bg_img = Image.open(bg_path).convert("RGB")
        return bg_img.resize(size, Image.Resampling.LANCZOS)


