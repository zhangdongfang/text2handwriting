import random
import os
import json
import cv2
import numpy as np
from PIL import Image, ImageDraw

def load_json(file_path):
    """加载 JSON 文件"""
    if not os.path.exists(file_path):
        return {}
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def get_random_color(palette=None):
    """从调色板或随机生成颜色"""
    if palette:
        return random.choice(palette)
    return (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))

def hex_to_rgb(color_str):
    """将十六进制、rgb() 或 rgba() 格式的颜色字符串转为 RGB 元组"""
    if not isinstance(color_str, str):
        return (0, 0, 0)
        
    color_str = color_str.strip().lower()
    
    if color_str.startswith('#'):
        color_str = color_str.lstrip('#')
        if len(color_str) == 3:
            color_str = ''.join([c*2 for c in color_str])
        try:
            return tuple(int(color_str[i:i+2], 16) for i in (0, 2, 4))
        except ValueError:
            return (0, 0, 0)
            
    if color_str.startswith('rgb'):
        # 处理 rgb(...) 或 rgba(...)
        # 提取括号内的内容
        start = color_str.find('(')
        end = color_str.find(')')
        if start != -1 and end != -1:
            content = color_str[start+1:end]
            parts = content.split(',')
            try:
                # 处理所有部分 (R, G, B, A?)
                result = []
                for i, p in enumerate(parts):
                    val = float(p.strip())
                    if i < 3:
                        result.append(int(round(val)))
                    else:
                        # 第四个部分是 Alpha (0-1)，转为 0-255
                        result.append(int(round(val * 255)))
                return tuple(result)
            except (ValueError, IndexError):
                return (0, 0, 0)
                
    return (0, 0, 0) # 默认返回黑色

def pil_to_cv2(pil_image):
    """Pillow 图片转 OpenCV 格式"""
    return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

def cv2_to_pil(cv2_image):
    """OpenCV 图片转 Pillow 格式"""
    return Image.fromarray(cv2.cvtColor(cv2_image, cv2.COLOR_BGR2RGB))

def random_offset(value, variance=0.1):
    """生成随机偏移值"""
    offset = value * variance
    return value + random.uniform(-offset, offset)
