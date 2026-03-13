import random
import math
from PIL import Image, ImageDraw

class DoodleEngine:
    """涂鸦引擎，生成随机线条、波浪、星星等"""
    def __init__(self, image):
        self.image = image
        self.draw = ImageDraw.Draw(self.image)
        self.width, self.height = image.size

    def draw_wavy_line(self, start_pos, end_pos, color, width=3):
        """绘制波浪线"""
        points = []
        x1, y1 = start_pos
        x2, y2 = end_pos
        length = math.sqrt((x2-x1)**2 + (y2-y1)**2)
        num_points = int(length / 5)
        
        for i in range(num_points):
            t = i / num_points
            curr_x = x1 + (x2 - x1) * t
            curr_y = y1 + (y2 - y1) * t
            # 添加正弦波偏移
            offset = 5 * math.sin(t * 10)
            points.append((curr_x, curr_y + offset))
        
        self.draw.line(points, fill=color, width=width, joint="round")

    def draw_star(self, center, size, color):
        """绘制简单的星星"""
        x, y = center
        points = []
        for i in range(10):
            angle = math.radians(i * 36)
            r = size if i % 2 == 0 else size / 2.5
            px = x + r * math.cos(angle - math.pi/2)
            py = y + r * math.sin(angle - math.pi/2)
            points.append((px, py))
        self.draw.polygon(points, fill=color)

    def draw_circle(self, center, radius, color, width=2):
        """绘制空心圆圈"""
        x, y = center
        self.draw.ellipse((x-radius, y-radius, x+radius, y+radius), outline=color, width=width)

    def draw_arrow(self, start, end, color, width=3):
        """绘制简单的箭头"""
        self.draw.line([start, end], fill=color, width=width)
        # 简单箭头头部计算
        x1, y1 = start
        x2, y2 = end
        angle = math.atan2(y2-y1, x2-x1)
        arrow_len = 15
        h1 = (x2 - arrow_len * math.cos(angle - math.pi/6), y2 - arrow_len * math.sin(angle - math.pi/6))
        h2 = (x2 - arrow_len * math.cos(angle + math.pi/6), y2 - arrow_len * math.sin(angle + math.pi/6))
        self.draw.line([h1, (x2, y2), h2], fill=color, width=width)

    def generate_random_doodles(self, density=10, color_engine=None):
        """随机生成一系列涂鸦"""
        for _ in range(density):
            color = color_engine.get_random_color() if color_engine else (200, 200, 200)
            doodle_type = random.choice(["line", "star", "circle", "arrow"])
            
            x = random.randint(0, self.width)
            y = random.randint(0, self.height)
            
            if doodle_type == "line":
                end_x = x + random.randint(-100, 100)
                end_y = y + random.randint(-50, 50)
                self.draw_wavy_line((x, y), (end_x, end_y), color)
            elif doodle_type == "star":
                self.draw_star((x, y), random.randint(10, 30), color)
            elif doodle_type == "circle":
                self.draw_circle((x, y), random.randint(10, 40), color)
            elif doodle_type == "arrow":
                end_x = x + random.randint(-80, 80)
                end_y = y + random.randint(-80, 80)
                self.draw_arrow((x, y), (end_x, end_y), color)
