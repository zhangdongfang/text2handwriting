import base64
import requests
import io
from PIL import Image
from config import SD_API_URL

class AIEnhance:
    """AI 增强模块，调用 Stable Diffusion img2img API"""
    def __init__(self, api_url=SD_API_URL):
        self.api_url = api_url

    def _pil_to_base64(self, image):
        """将 PIL Image 转换为 base64 字符串"""
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode("utf-8")

    def _base64_to_pil(self, base64_str):
        """将 base64 字符串转换为 PIL Image"""
        image_data = base64.b64decode(base64_str)
        return Image.open(io.BytesIO(image_data))

    def enhance(self, image, prompt="handwritten, scrapbook, high quality, sticker, doodle", denoising_strength=0.3):
        """
        调用 SD API 进行图像增强
        :param image: PIL Image 实例
        :param prompt: 提示词
        :param denoising_strength: 重绘幅度，较低值保持原图结构，较高值增加艺术感
        """
        if not self.api_url:
            print("SD API URL is not set. Skipping AI enhancement.")
            return image
            
        payload = {
            "init_images": [self._pil_to_base64(image)],
            "prompt": prompt,
            "negative_prompt": "blurry, low quality, distorted text, ugly",
            "denoising_strength": denoising_strength,
            "sampler_name": "Euler a",
            "steps": 20,
            "cfg_scale": 7,
            "width": image.width,
            "height": image.height
        }
        
        try:
            response = requests.post(self.api_url, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                return self._base64_to_pil(result['images'][0])
            else:
                print(f"SD API error: {response.status_code}, {response.text}")
                return image
        except Exception as e:
            print(f"Error calling SD API: {e}")
            return image
