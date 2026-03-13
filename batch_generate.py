import os
import argparse
import multiprocessing
from multiprocessing import Pool
from generator import Generator
from config import OUTPUT_DIR, STYLES_DIR, DEFAULT_STYLE
from utils import load_json

def process_single_text(args):
    """单条文本生成任务"""
    text, output_path, style_config = args
    try:
        gen = Generator(style_config)
        gen.generate(text, output_path)
        return True
    except Exception as e:
        print(f"Error processing text: {text[:20]}... Error: {e}")
        return False

def batch_generate(input_file, style_name=DEFAULT_STYLE):
    if not os.path.exists(input_file):
        print(f"Input file not found: {input_file}")
        return
        
    with open(input_file, 'r', encoding='utf-8') as f:
        texts = [line.strip() for line in f.readlines() if line.strip()]
        
    if not texts:
        print("No valid text found in input file.")
        return
        
    style_path = os.path.join(STYLES_DIR, style_name)
    style_config = load_json(style_path)

    tasks = []
    for i, text in enumerate(texts):
        output_path = os.path.join(OUTPUT_DIR, f"{os.path.splitext(style_name)[0]}_{i:03d}.png")
        tasks.append((text, output_path, style_config))
        
    num_cores = multiprocessing.cpu_count()
    print(f"Starting batch generation with {num_cores} cores for {len(texts)} tasks using style '{style_name}'...")
    
    with Pool(processes=num_cores) as pool:
        results = pool.map(process_single_text, tasks)
        
    success_count = sum(1 for r in results if r)
    print(f"Batch generation completed! Successfully generated {success_count}/{len(texts)} images.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch generate handwriting style images.")
    parser.add_argument("--style", type=str, default=DEFAULT_STYLE, help=f"Style template name from '{STYLES_DIR}'. Default: {DEFAULT_STYLE}")
    parser.add_argument("--input", type=str, default="texts.txt", help="Input text file. Default: texts.txt")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        with open(args.input, 'w', encoding='utf-8') as f:
            f.write("今天天气真好，一起去公园野餐吧！\n")
            f.write("学习笔记：Python 图像处理实战。\n")
            f.write("保持热爱，奔赴山海。\n")

    batch_generate(args.input, args.style)
