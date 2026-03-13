import random
import numpy as np
from utils import hex_to_rgb

class ColorEngine:
    """颜色管理与调色板引擎"""
    def __init__(self, palette=None):
        """
        :param palette: 十六进制颜色字符串列表或 RGB 元组列表，如 ["#FF6B6B", "#FFD93D"] 或 [(255, 107, 107), (255, 217, 61)]
        """
        if palette:
            # 如果已经是 RGB 元组，直接使用；如果是字符串，转换为 RGB 元组
            self.palette = []
            for color in palette:
                if isinstance(color, tuple) and len(color) == 3:
                    self.palette.append(color)  # 已经是 RGB 元组
                elif isinstance(color, str):
                    self.palette.append(hex_to_rgb(color))  # 字符串需要转换
                else:
                    self.palette.append((0, 0, 0))  # 默认黑色
        else:
            self.palette = None

    def get_random_color(self):
        """从调色板随机获取颜色，或者完全随机"""
        if self.palette:
            return random.choice(self.palette)
        return (random.randint(0, 150), random.randint(0, 150), random.randint(0, 150)) # 默认生成深色，适合写字

    def get_gradient_color(self, start_color, end_color, steps, current_step):
        """
        生成两个颜色之间的渐变色
        :param start_color: (R, G, B)
        :param end_color: (R, G, B)
        :param steps: 总步长
        :param current_step: 当前步长
        """
        if steps <= 1:
            return start_color
        ratio = current_step / (steps - 1)
        r = int(start_color[0] + (end_color[0] - start_color[0]) * ratio)
        g = int(start_color[1] + (end_color[1] - start_color[1]) * ratio)
        b = int(start_color[2] + (end_color[2] - start_color[2]) * ratio)
        return (r, g, b)

    def get_random_palette_color(self, count=1):
        """从调色板获取指定数量的颜色"""
        if not self.palette:
            return [self.get_random_color() for _ in range(count)]
        return random.sample(self.palette, min(count, len(self.palette)))
