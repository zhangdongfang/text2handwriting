import random

class LayoutEngine:
    """文本布局引擎，负责分行、对齐、偏移"""
    def __init__(self, width=1024, height=1024, margin=50):
        self.width = width
        self.height = height
        self.margin = margin
        self.usable_width = width - 2 * margin
        self.usable_height = height - 2 * margin

    def wrap_text(self, text, font):
        """根据实际像素宽度自动换行"""
        lines = []
        current_line = ""
        
        # 处理显式的换行符
        paragraphs = text.split('\n')
        
        for paragraph in paragraphs:
            if not paragraph:
                lines.append("")
                continue
                
            for char in paragraph:
                test_line = current_line + char
                # 获取文字宽度
                try:
                    line_width = font.getlength(test_line)
                except AttributeError:
                    # 兼容旧版本 Pillow
                    line_width = font.getsize(test_line)[0]
                
                if line_width <= self.usable_width:
                    current_line = test_line
                else:
                    lines.append(current_line)
                    current_line = char
            
            if current_line:
                lines.append(current_line)
                current_line = ""
                
        return lines

    def calculate_positions(self, lines, font, line_spacing=1.5, alignment="left"):
        """计算每一行文字的 (x, y) 坐标"""
        positions = []
        total_lines = len(lines)
        
        # 获取字体实际高度
        try:
            # Pillow 10.0.0+
            metrics = font.getmetrics()
            ascent, descent = metrics
            font_height = ascent + descent
        except AttributeError:
            # 兼容旧版本
            font_height = font.getsize("H")[1]
            
        line_height = font_height * line_spacing
        
        # 计算垂直起始位置
        total_content_height = total_lines * line_height
        
        # 如果文本太多，超出高度，从 margin 开始排，否则垂直居中
        if total_content_height > self.usable_height:
            start_y = self.margin
        else:
            start_y = (self.height - total_content_height) / 2
        
        for i, line in enumerate(lines):
            # 基础 y 坐标，加上微小随机垂直偏移
            y = start_y + i * line_height + random.uniform(-3, 3)
            
            # 计算文字实际宽度
            try:
                text_width = font.getlength(line)
            except AttributeError:
                text_width = font.getsize(line)[0]
            
            # 计算 x 坐标
            if alignment == "left":
                x = self.margin + random.uniform(-5, 5)
            elif alignment == "center":
                x = (self.width - text_width) / 2 + random.uniform(-10, 10)
            else: # right
                x = self.width - self.margin - text_width + random.uniform(-5, 5)
                
            positions.append((x, y))
            
        return positions

    def get_layout(self, text, font, alignment="left", line_spacing=1.5):
        """一键获取布局结果"""
        lines = self.wrap_text(text, font)
        positions = self.calculate_positions(lines, font, alignment=alignment, line_spacing=line_spacing)
        return list(zip(lines, positions))
