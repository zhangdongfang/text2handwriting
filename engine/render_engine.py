import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

class RenderEngine:
    """文字渲染引擎，负责绘制文字及其效果"""
    def __init__(self, image):
        self.image = image
        self.draw = ImageDraw.Draw(self.image)

    def draw_gradient_text(self, layout_results, font, start_color, end_color, **kwargs):
        """绘制带有渐变色的文字（全局渐变模式）"""
        if not layout_results:
            return

        # 1. 计算所有文字的整体包围盒
        all_x = []
        all_y = []
        for text, (x, y) in layout_results:
            all_x.append(x)
            all_y.append(y)
            try:
                text_width = font.getlength(text)
                metrics = font.getmetrics()
                text_height = metrics[0] + metrics[1]
            except AttributeError:
                text_width, text_height = self.draw.textsize(text, font=font)
            all_x.append(x + text_width)
            all_y.append(y + text_height)

        min_x, max_x = min(all_x), max(all_x)
        min_y, max_y = min(all_y), max(all_y)
        total_height = max_y - min_y if max_y > min_y else 1

        # 2. 逐行绘制
        for text, (x, y) in layout_results:
            current_x = x
            for char in text:
                # 根据字符所在的垂直位置计算渐变比例（从上到下渐变）
                ratio = (y - min_y) / total_height
                r = int(start_color[0] + (end_color[0] - start_color[0]) * ratio)
                g = int(start_color[1] + (end_color[1] - start_color[1]) * ratio)
                b = int(start_color[2] + (end_color[2] - start_color[2]) * ratio)
                color = (r, g, b)

                # 计算下一个字符的位置
                try:
                    char_advance = font.getlength(char)
                except AttributeError:
                    char_advance = self.draw.textsize(char, font=font)[0]

                self.draw_text(char, (current_x, y), font, color=color, **kwargs)
                current_x += char_advance

    def draw_text(self, text, position, font, color=(0, 0, 0), rotation=None, outline_color=None, outline_width=0, shadow_color=None, shadow_offset=(2, 2), char_rotation_range=0, char_offset_range=0, char_scale_variance=0, char_spacing_variance=0, char_gradient=None):
        """核心绘制函数，支持单字符特效和单字渐变"""
        # 如果是多字符字符串且需要单字符特效，递归调用自身处理每个字符
        if len(text) > 1 and (char_rotation_range > 0 or char_offset_range > 0 or char_scale_variance > 0 or char_spacing_variance > 0 or char_gradient):
            current_x, base_y = position
            for char in text:
                # 处理单字符绘制
                char_advance = self.draw_single_char(char, (current_x, base_y), font, color, rotation, outline_color, outline_width, shadow_color, shadow_offset, char_rotation_range, char_offset_range, char_scale_variance, char_gradient)
                # 更新位置
                spacing_offset = random.uniform(-char_spacing_variance, char_spacing_variance)
                current_x += char_advance + spacing_offset
            return

        # 单字符绘制逻辑（或者是简单的多行绘制逻辑回退）
        self.draw_single_char(text, position, font, color, rotation, outline_color, outline_width, shadow_color, shadow_offset, char_rotation_range, char_offset_range, char_scale_variance, char_gradient)

    def draw_single_char(self, char, position, font, color, rotation, outline_color, outline_width, shadow_color, shadow_offset, char_rotation_range, char_offset_range, char_scale_variance, char_gradient):
        """绘制单个字符，处理旋转、缩放和渐变"""
        x, y = position
        
        # 1. 缩放处理
        scale_factor = 1.0 + random.uniform(-char_scale_variance, char_scale_variance)
        scaled_font_size = max(10, int(font.size * scale_factor)) # 确保字号不小于10
        try:
            scaled_font = font.font_variant(size=scaled_font_size)
        except AttributeError:
            scaled_font = ImageFont.truetype(font.path, scaled_font_size)

        # 2. 获取字符尺寸
        try:
            bbox = self.draw.textbbox((0, 0), char, font=scaled_font)
            char_w = bbox[2] - bbox[0]
            char_h = bbox[3] - bbox[1]
            advance_w = scaled_font.getlength(char)
        except AttributeError:
            char_w, char_h = self.draw.textsize(char, font=scaled_font)
            advance_w = char_w

        # 确保尺寸有效
        char_w, char_h = max(1, char_w), max(1, char_h)

        # 3. 创建画布（带足够填充以防裁剪）
        padding = max(outline_width, abs(shadow_offset[0]), abs(shadow_offset[1])) + 10
        temp_w, temp_h = int(char_w + padding * 2), int(char_h + padding * 2)
        char_canvas = Image.new("RGBA", (temp_w, temp_h), (255, 255, 255, 0))
        char_draw = ImageDraw.Draw(char_canvas)
        base_pos = (padding - bbox[0] if 'bbox' in locals() else padding, padding - bbox[1] if 'bbox' in locals() else padding)

        # 4. 绘制效果（阴影和描边）
        if shadow_color:
            char_draw.text((base_pos[0] + shadow_offset[0], base_pos[1] + shadow_offset[1]), char, font=scaled_font, fill=shadow_color)
        if outline_color and outline_width > 0:
            for dx in range(-outline_width, outline_width + 1):
                for dy in range(-outline_width, outline_width + 1):
                    if dx != 0 or dy != 0:
                        char_draw.text((base_pos[0] + dx, base_pos[1] + dy), char, font=scaled_font, fill=outline_color)

        # 5. 绘制文字主体（处理单字渐变）
        if char_gradient and len(char_gradient) == 2:
            # 创建单字渐变蒙版
            c1 = char_gradient[0] if isinstance(char_gradient[0], tuple) else (0,0,0)
            c2 = char_gradient[1] if isinstance(char_gradient[1], tuple) else (0,0,0)
            
            # 先用白色画出文字作为蒙版
            mask_img = Image.new("L", (temp_w, temp_h), 0)
            mask_draw = ImageDraw.Draw(mask_img)
            mask_draw.text(base_pos, char, font=scaled_font, fill=255)
            
            # 创建渐变层
            grad_layer = Image.new("RGBA", (temp_w, temp_h), (0, 0, 0, 0))
            grad_draw = ImageDraw.Draw(grad_layer)
            for iy in range(temp_h):
                ratio = iy / temp_h
                r = int(c1[0] + (c2[0] - c1[0]) * ratio)
                g = int(c1[1] + (c2[1] - c1[1]) * ratio)
                b = int(c1[2] + (c2[2] - c1[2]) * ratio)
                grad_draw.line([(0, iy), (temp_w, iy)], fill=(r, g, b, 255))
            
            # 合并渐变文字
            char_canvas.paste(grad_layer, (0, 0), mask_img)
        else:
            char_draw.text(base_pos, char, font=scaled_font, fill=color)

        # 6. 旋转处理
        char_rot = rotation if rotation is not None else random.uniform(-char_rotation_range, char_rotation_range)
        if char_rot != 0:
            char_canvas = char_canvas.rotate(char_rot, resample=Image.BICUBIC, expand=True)

        # 7. 计算最终位置并粘贴
        offset_y = random.uniform(-char_offset_range, char_offset_range)
        # 居中对齐粘贴，防止旋转后位置大幅偏移
        paste_x = int(x - (char_canvas.width - char_w) / 2)
        paste_y = int(y - (char_canvas.height - char_h) / 2 + offset_y)
        self.image.paste(char_canvas, (paste_x, paste_y), char_canvas)

        return advance_w
        
        # 旋转
        if rotation != 0:
            rotated_text = text_img.rotate(rotation, resample=Image.BICUBIC, expand=True)
        else:
            rotated_text = text_img

        # 计算粘贴位置并合并到主图
        paste_x = int(x - (rotated_text.width - text_width) / 2)
        paste_y = int(y - (rotated_text.height - text_height) / 2)
        self.image.paste(rotated_text, (paste_x, paste_y), rotated_text)

    def draw_multi_line_text(self, layout_results, font, color_engine, **kwargs):
        for text, position in layout_results:
            color = color_engine.get_random_color()
            rotation = random.uniform(-3, 3)
            self.draw_text(text, position, font, color=color, rotation=rotation, **kwargs)

    def draw_char_gradient_text(self, layout_results, font, color_engine, **kwargs):
        """以字符为单位，实现彩虹渐变渲染"""
        char_x, char_y = 0, 0
        color_index = 0
        
        for text, position in layout_results:
            char_x, char_y = position
            for char in text:
                color = color_engine.palette[color_index % len(color_engine.palette)]
                rotation = random.uniform(-5, 5)
                
                self.draw_text(char, (char_x, char_y), font, color=color, rotation=rotation, **kwargs)
                
                # 更新下一个字符的位置
                try:
                    char_width = font.getlength(char)
                except AttributeError: # Fallback for older Pillow
                    char_width = self.draw.textsize(char, font=font)[0]
                char_x += char_width + random.uniform(-2, 2) # 增加随机字符间距
                color_index += 1

    def _get_effects(self, style_config):
        """从配置中提取特效参数"""
        return {
            "outline_color": style_config.get("outline_color"),
            "outline_width": style_config.get("outline_width", 0),
            "shadow_color": style_config.get("shadow_color"),
            "shadow_offset": tuple(style_config.get("shadow_offset", (2, 2)))
        }

    def get_result(self):
        return self.image
