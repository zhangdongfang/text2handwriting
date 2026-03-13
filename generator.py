import os
import random
from PIL import Image
from config import DEFAULT_WIDTH, DEFAULT_HEIGHT, STYLES_DIR, DEFAULT_STYLE
from utils import load_json, hex_to_rgb

from engine.font_pool import FontPool
from engine.color_engine import ColorEngine
from engine.background_engine import BackgroundEngine
from engine.layout_engine import LayoutEngine
from engine.render_engine import RenderEngine
from engine.doodle_engine import DoodleEngine
from engine.sticker_engine import StickerEngine
from engine.ai_enhance import AIEnhance

class Generator:
    """主生成器，协调各个引擎完成图片生成"""
    def __init__(self, style_config=None):
        self.update_style(style_config)
        self.font_pool = FontPool()
        self.background_engine = BackgroundEngine()
        self.ai_enhance = AIEnhance()

    def update_style(self, style_config=None):
        """加载或更新风格配置"""
        if style_config is None:
            style_path = os.path.join(STYLES_DIR, DEFAULT_STYLE)
            self.style_config = load_json(style_path)
        else:
            self.style_config = style_config
        
        # 确保调色板颜色是 RGB 元组
        if "palette" in self.style_config and self.style_config["palette"]:
            self.style_config["palette"] = [hex_to_rgb(c) if isinstance(c, str) else c for c in self.style_config["palette"]]
        if "background_color" in self.style_config and isinstance(self.style_config["background_color"], str):
            self.style_config["background_color"] = hex_to_rgb(self.style_config["background_color"])
        if "outline_color" in self.style_config and isinstance(self.style_config["outline_color"], str):
            self.style_config["outline_color"] = hex_to_rgb(self.style_config["outline_color"])
        if "shadow_color" in self.style_config and isinstance(self.style_config["shadow_color"], str):
            self.style_config["shadow_color"] = hex_to_rgb(self.style_config["shadow_color"])

    def _get_render_options(self):
        """从 style_config 中提取渲染相关的参数"""
        valid_keys = [
            "outline_color", "outline_width", "shadow_color", "shadow_offset",
            "char_rotation_range", "char_offset_range", "char_scale_variance", "char_spacing_variance",
            "gradient_mode"
        ]
        return {k: self.style_config[k] for k in valid_keys if k in self.style_config}

    def generate(self, text, output_path=None, use_ai=False):
        print(f"Generating image for: {text[:20]}...")
        
        # 动态初始化引擎
        color_engine = ColorEngine(palette=self.style_config.get("palette"))
        layout_engine = LayoutEngine(DEFAULT_WIDTH, DEFAULT_HEIGHT)

        # 1. 生成背景
        bg_style = self.style_config.get("background_style", "noise")
        bg_color = self.style_config.get("background_color")
        image = self.background_engine.generate(style=bg_style, size=(DEFAULT_WIDTH, DEFAULT_HEIGHT), custom_color=bg_color)
        
        # 2. 添加涂鸦装饰
        doodle_engine = DoodleEngine(image)
        doodle_density = self.style_config.get("doodle_density", 10)
        doodle_engine.generate_random_doodles(density=doodle_density, color_engine=color_engine)
        
        # 3. 准备渲染
        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        render_engine = RenderEngine(image)
        font_size = self.font_pool.get_random_font_size(
            min_size=self.style_config.get("font_min_size", 40),
            max_size=self.style_config.get("font_max_size", 70)
        )
        
        font_choice = self.style_config.get("font_choice", "随机字体")
        font = self.font_pool.get_font(font_name=font_choice, size=font_size)
        alignment = self.style_config.get("alignment", random.choice(["left", "center"]))
        line_spacing = self.style_config.get("line_spacing", 1.5)
        layout_results = layout_engine.get_layout(text, font, alignment=alignment, line_spacing=line_spacing)

        font_name = os.path.basename(font.path)

        render_options = self._get_render_options()

        # 4. 根据风格选择渲染模式
        font_color_gradient = self.style_config.get("font_color_gradient")
        gradient_mode = render_options.pop("gradient_mode", "global")

        if font_color_gradient and len(font_color_gradient) == 2:
            start_color = hex_to_rgb(font_color_gradient[0])
            end_color = hex_to_rgb(font_color_gradient[1])
            
            if gradient_mode == "char":
                # 单字渐变模式
                for line_text, line_pos in layout_results:
                    render_engine.draw_text(line_text, line_pos, font, char_gradient=(start_color, end_color), **render_options)
            else:
                # 全局渐变模式
                render_engine.draw_gradient_text(layout_results, font, start_color, end_color, **render_options)
        else:
            font_color = color_engine.get_random_color()
            render_engine.draw_multi_line_text(layout_results, font, color_engine, **render_options)
        
        # 5. 添加贴纸
        sticker_engine = StickerEngine(image)
        sticker_density = self.style_config.get("sticker_density", 5)
        sticker_engine.add_random_stickers(density=sticker_density)
        
        final_image = render_engine.get_result()
        
        if use_ai:
            final_image = self.ai_enhance.enhance(final_image)
            
        if output_path:
            final_image.save(output_path)
            print(f"Image saved to: {output_path}")
            
        return final_image, font_name

if __name__ == "__main__":
    # 测试代码
    config = load_json(os.path.join(STYLES_DIR, "guka.json"))
    gen = Generator(config)
    test_text = "这是一段咕卡风格的测试文本，每一个字都有不同的颜色和特效。"
    gen.generate(test_text, "test_guka_output.png")

    config = load_json(os.path.join(STYLES_DIR, "minimal.json"))
    gen.update_style(config)
    test_text = "这是一段简约风格的测试文本。"
    gen.generate(test_text, "test_minimal_output.png")
