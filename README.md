# Text2Handwriting

这是一个功能强大的 Python 工具，用于将中文文本自动生成具有“艺术手写风格 / 手账风格”的图片。支持批量生成、多线程处理、随机字体、涂鸦装饰和贴纸系统。

## 项目特点
- **支持中文文本**：完美处理中文字符渲染。
- **批量生成**：支持从文本文件读取多行内容，并行生成图片。
- **高度自定义**：支持随机字体、随机颜色、随机布局、描边、阴影等多种渲染效果。
- **装饰系统**：内置涂鸦引擎（生成波浪线、星星、圆圈等）和贴纸系统。
- **多风格支持**：内置多种 JSON 风格模板（可爱、学习笔记、简约）。
- **AI 增强（可选）**：支持调用 Stable Diffusion API 进行图片风格增强。

## 目录结构
```text
text2handwriting/
├── fonts/          # 存放 .ttf / .otf 字体文件
├── stickers/       # 存放透明 .png 贴纸图片
├── backgrounds/    # 存放背景图片
├── styles/         # 风格模板 (JSON 格式)
├── engine/         # 核心渲染与装饰引擎
├── generator.py    # 主生成类
├── batch_generate.py # 批量生成入口
├── config.py       # 配置文件
└── requirements.txt # 依赖列表
```

## 安装与运行

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 准备资源 (重要)
由于本项目为开源代码，不包含版权字体和贴纸：
- 请将您的手写风格字体（.ttf 或 .otf）放入 `fonts/` 目录。
- 请将透明背景的 PNG 贴纸放入 `stickers/` 目录。

### 3. 单张生成测试
运行 `generator.py` 将生成一张测试图片：
```bash
python generator.py
```

### 4. 批量生成
在 `texts.txt` 中输入多行文本（每行生成一张图片），然后运行：
```bash
python batch_generate.py
```

## 风格定制
您可以在 `styles/` 目录下的 JSON 文件中修改：
- `palette`: 颜色列表。
- `background_style`: `white`, `gradient`, `noise`, `image`。
- `doodle_density`: 涂鸦密度。
- `sticker_density`: 贴纸密度。
- `font_min_size` / `font_max_size`: 字体随机范围。

## 技术栈
- **Pillow**: 基础图像绘制与文本渲染。
- **OpenCV & NumPy**: 高级图像处理与背景生成。
- **Multiprocessing**: 多核并行处理。
- **Requests**: AI 增强 API 调用。
