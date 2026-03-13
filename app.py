import gradio as gr
import os
from generator import Generator
from config import STYLES_DIR, FONTS_DIR
from utils import load_json, hex_to_rgb

# 全局生成器实例
gen = Generator()

def load_style_choices():
    """加载所有风格，返回一个(中文名, 文件名)的元组列表"""
    styles = []
    for filename in os.listdir(STYLES_DIR):
        if filename.endswith(".json"):
            try:
                config = load_json(os.path.join(STYLES_DIR, filename))
                display_name = config.get("name_cn", filename.replace(".json", ""))
                styles.append((display_name, filename))
            except Exception:
                # Fallback for malformed or unreadable json files
                styles.append((filename.replace(".json", ""), filename))
    return styles

# 获取所有可用风格
style_choices = load_style_choices()

# 默认调色板数量
PALETTE_COUNT = 3

def get_font_choices():
    """扫描字体目录，返回可选字体列表"""
    choices = ["随机字体"]
    try:
        choices.extend([f for f in os.listdir(FONTS_DIR) if f.lower().endswith(('.ttf', '.otf'))])
    except FileNotFoundError:
        pass
    return choices

# 获取所有可用风格和字体
style_choices = load_style_choices()
font_choices = get_font_choices()

def generate_image_from_ui(text, style_filename, font_choice, min_size, max_size, line_spacing, doodle_den, sticker_den, char_rot, char_off, char_scale, char_space, start_color, end_color, grad_mode):
    """UI调用的生成函数"""
    if not text:
        return None, ""

    # 加载并更新风格配置
    style_config = load_json(os.path.join(STYLES_DIR, style_filename))
    
    style_config["font_choice"] = font_choice
    style_config["font_min_size"] = int(min_size)
    style_config["font_max_size"] = int(max_size)
    style_config["line_spacing"] = float(line_spacing)
    style_config["doodle_density"] = int(doodle_den)
    style_config["sticker_density"] = int(sticker_den)
    style_config["char_rotation_range"] = int(char_rot)
    style_config["char_offset_range"] = int(char_off)
    style_config["char_scale_variance"] = float(char_scale)
    style_config["char_spacing_variance"] = float(char_space)
    style_config["gradient_mode"] = "char" if grad_mode == "单字渐变" else "global"
    
    # 使用渐变颜色选择器的值
    if start_color and end_color:
        style_config["font_color_gradient"] = [start_color, end_color]

    gen.update_style(style_config)
    img, font_name = gen.generate(text)
    return img, f"当前字体: {font_name}"

def update_ui_from_style(style_name):
    """选择一个风格后，更新界面上的控件值"""
    config = load_json(os.path.join(STYLES_DIR, style_name))
    gradient = config.get('font_color_gradient', ["#1D1D1F", "#424245"])
    grad_mode = "单字渐变" if config.get("gradient_mode") == "char" else "全段渐变"
    
    updates = {
        font_min_slider: config.get('font_min_size', 30),
        font_max_slider: config.get('font_max_size', 60),
        spacing_slider: config.get('line_spacing', 1.5),
        doodle_slider: config.get('doodle_density', 10),
        sticker_slider: config.get('sticker_density', 5),
        char_rot_slider: config.get('char_rotation_range', 0),
        char_off_slider: config.get('char_offset_range', 0),
        char_scale_slider: config.get('char_scale_variance', 0),
        char_space_slider: config.get('char_spacing_variance', 0),
        start_color_picker: gradient[0] if len(gradient) > 0 else "#1D1D1F",
        end_color_picker: gradient[1] if len(gradient) > 1 else "#424245",
        grad_mode_radio: grad_mode,
    }
    return list(updates.values())

# 构建 Gradio 界面
with gr.Blocks(theme=gr.themes.Soft(), title="Text2Handwriting - Apple Aesthetic") as app:
    gr.Markdown("""
    # 🎨 Text2Handwriting
    ### 为您的文字注入艺术灵魂。受苹果美学启发，追求极致的极简与优雅。
    """)
    
    with gr.Row():
        with gr.Column(scale=1):
            with gr.Group():
                gr.Markdown("### 📝 内容与核心设定")
                text_input = gr.Textbox(
                    label="🖊️ 输入文本", 
                    placeholder="在此输入您的灵感...", 
                    lines=8
                )
                style_dropdown = gr.Dropdown(
                    label="✨ 风格模板", 
                    choices=style_choices, 
                    value=style_choices[0][1] if style_choices else None,
                    container=True
                )
                font_dropdown = gr.Dropdown(
                    label="🖋️ 精选字体", 
                    choices=font_choices, 
                    value="随机字体"
                )
            
            with gr.Group():
                gr.Markdown("### 🌈 色彩与艺术渐变")
                with gr.Row():
                    start_color_picker = gr.ColorPicker(label="起始颜色", scale=1)
                    end_color_picker = gr.ColorPicker(label="结束颜色", scale=1)
                grad_mode_radio = gr.Radio(
                    label="渐变模式", 
                    choices=["全段渐变", "单字渐变"], 
                    value="全段渐变"
                )
                gr.Markdown("<small>全段渐变：从上到下的颜色流动。单字渐变：每个汉字内部独立的颜色流动。</small>")

            with gr.Accordion("⚙️ 专家级排版参数", open=False):
                with gr.Row():
                    font_min_slider = gr.Slider(label="最小字号", minimum=10, maximum=100, value=30, step=1)
                    font_max_slider = gr.Slider(label="最大字号", minimum=20, maximum=150, value=60, step=1)
                with gr.Row():
                    spacing_slider = gr.Slider(label="行间距", minimum=1.0, maximum=3.0, value=1.5, step=0.1)
                with gr.Row():
                    doodle_slider = gr.Slider(label="涂鸦密度", minimum=0, maximum=50, value=10, step=1)
                    sticker_slider = gr.Slider(label="贴纸密度", minimum=0, maximum=30, value=5, step=1)

            with gr.Accordion("✍️ 字体动态性 (随机抖动)", open=False):
                char_rot_slider = gr.Slider(label="旋转抖动 (±度)", minimum=0, maximum=45, value=0, step=1)
                char_off_slider = gr.Slider(label="位移抖动 (±像素)", minimum=0, maximum=20, value=0, step=1)
                char_scale_slider = gr.Slider(label="比例抖动 (±%)", minimum=0, maximum=0.5, value=0, step=0.01)
                char_space_slider = gr.Slider(label="间距抖动 (±像素)", minimum=0, maximum=10, value=0, step=1)

            submit_btn = gr.Button("✨ 生成艺术图片", variant="primary", size="lg")

        with gr.Column(scale=1):
            with gr.Group():
                gr.Markdown("### 🖼️ 预览结果")
                image_output = gr.Image(
                    label="预览", 
                    type="pil", 
                    interactive=False
                )
                font_info_text = gr.Label(label="当前应用字体")

    # 绑定事件
    style_dropdown.change(
        fn=update_ui_from_style, 
        inputs=[style_dropdown], 
        outputs=[
            font_min_slider, font_max_slider, spacing_slider, 
            doodle_slider, sticker_slider, 
            char_rot_slider, char_off_slider, char_scale_slider, char_space_slider,
            start_color_picker, end_color_picker, grad_mode_radio
        ]
    )
    
    submit_btn.click(
        fn=generate_image_from_ui, 
        inputs=[
            text_input, style_dropdown, font_dropdown, 
            font_min_slider, font_max_slider, spacing_slider, 
            doodle_slider, sticker_slider, 
            char_rot_slider, char_off_slider, char_scale_slider, char_space_slider,
            start_color_picker, end_color_picker, grad_mode_radio
        ],
        outputs=[image_output, font_info_text]
    )
    
    # 初始加载默认风格的UI值
    app.load(
        fn=update_ui_from_style,
        inputs=[style_dropdown],
        outputs=[
            font_min_slider, font_max_slider, spacing_slider, 
            doodle_slider, sticker_slider, 
            char_rot_slider, char_off_slider, char_scale_slider, char_space_slider,
            start_color_picker, end_color_picker, grad_mode_radio
        ]
    )

if __name__ == "__main__":
    app.launch()
