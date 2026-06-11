"""
图像生成模块
调用本地 Stable Diffusion WebUI API 生成角色图片
"""
import base64
import io
import requests
from PIL import Image
from config import (
    SD_TXT2IMG_URL, SD_OPTIONS_URL,
    DEFAULT_STEPS, DEFAULT_CFG_SCALE, DEFAULT_WIDTH, DEFAULT_HEIGHT, DEFAULT_SAMPLER
)


def check_sd_connection() -> dict:
    """检测 SD WebUI API 是否可用"""
    try:
        resp = requests.get(SD_OPTIONS_URL, timeout=15)
        if resp.status_code == 200:
            return {"connected": True, "error": ""}
        return {"connected": False, "error": f"SD API 返回异常状态码: {resp.status_code}"}
    except requests.exceptions.ConnectionError:
        return {"connected": False, "error": "无法连接到 SD WebUI。请确保已启动 SD WebUI 并添加 --api 参数"}
    except Exception as e:
        return {"connected": False, "error": f"连接检测失败: {str(e)}"}


def generate_image(
    prompt: str,
    negative_prompt: str = "",
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
    steps: int = DEFAULT_STEPS,
    cfg_scale: float = DEFAULT_CFG_SCALE,
    sampler: str = DEFAULT_SAMPLER,
    seed: int = -1
) -> dict:
    """
    调用 SD WebUI txt2img API 生成图片

    参数:
        prompt: 正向提示词（英文）
        negative_prompt: 反向提示词
        width, height: 图片尺寸
        steps: 采样步数
        cfg_scale: CFG引导系数
        sampler: 采样器名称
        seed: 随机种子，-1表示随机

    返回:
        dict: {
            "image": PIL.Image对象 或 None,
            "seed": 实际使用的种子,
            "success": True/False,
            "error": "错误信息"
        }
    """
    # 先检测连接
    connection = check_sd_connection()
    if not connection["connected"]:
        return {"image": None, "seed": seed, "success": False, "error": connection["error"]}

    payload = {
        "prompt": prompt + ", masterpiece, best quality",
        "negative_prompt": negative_prompt or "lowres, bad anatomy, bad hands, cropped, worst quality",
        "steps": steps,
        "cfg_scale": cfg_scale,
        "width": width,
        "height": height,
        "sampler_name": sampler,
        "seed": seed,
        "batch_size": 1
    }

    try:
        resp = requests.post(SD_TXT2IMG_URL, json=payload, timeout=120)
        if resp.status_code != 200:
            return {"image": None, "seed": seed, "success": False, "error": f"SD API 返回错误: {resp.status_code}"}

        data = resp.json()
        # SD API 返回的图片是 base64 编码
        image_b64 = data["images"][0]
        image_bytes = base64.b64decode(image_b64)
        image = Image.open(io.BytesIO(image_bytes))

        # 获取实际使用的seed
        actual_seed = seed
        try:
            # SD API 的 info 字段是 JSON 字符串
            info = data.get("info", "{}")
            import json
            info_json = json.loads(info) if isinstance(info, str) else info
            actual_seed = info_json.get("seed", seed)
        except:
            pass

        return {"image": image, "seed": actual_seed, "success": True, "error": ""}

    except Exception as e:
        return {"image": None, "seed": seed, "success": False, "error": f"生成失败: {str(e)}"}


def generate_with_style(prompt: str, negative_prompt: str, style: str) -> dict:
    """
    根据指定风格生成角色图片
    在prompt后追加风格关键词
    """
    style_tags = {
        "日系赛璐璐": "anime style, cel shading, clean lines, flat colors, anime screenshot",
        "赛博朋克": "cyberpunk style, neon lights, futuristic city, glowing effects, sci-fi, digital art",
        "水墨古风": "ink wash painting style, traditional chinese art, watercolor texture, elegant brush strokes",
        "厚涂写实": "semi-realistic, digital painting, thick paint style, textured brushwork, detailed shading",
        "Q版可爱": "chibi style, cute, deformed, big head, small body, kawaii, simple lines",
    }

    style_modifier = style_tags.get(style, "")
    full_prompt = f"{prompt}, {style_modifier}" if style_modifier else prompt

    return generate_image(full_prompt, negative_prompt)


def generate_expressions(prompt: str, negative_prompt: str, count: int = 4) -> list:
    """
    生成同一角色的不同表情差分
    通过在prompt中追加表情描述实现
    """
    expressions = [
        ("开心", "happy, smiling, eyes closed, joyful expression"),
        ("害羞", "shy, blushing, looking away, embarrassed"),
        ("惊讶", "surprised, wide eyes, open mouth, shocked expression"),
        ("傲娇", "tsundere, annoyed, looking away, slight blush, pouting"),
        ("悲伤", "sad, tears, sorrowful expression, downturned eyes"),
        ("认真", "serious, determined, focused eyes, intense expression"),
    ]

    results = []
    for i in range(min(count, len(expressions))):
        exp_name, exp_tag = expressions[i]
        full_prompt = f"{prompt}, {exp_tag}"
        result = generate_image(full_prompt, negative_prompt)
        result["label"] = exp_name
        results.append(result)

    return results


def generate_seed_exploration(
    prompt: str,
    negative_prompt: str = "",
    count: int = 4,
    width: int = 1024,
    height: int = 1024,
    steps: int = 25,
    cfg_scale: float = 7.0,
    sampler: str = "DPM++ 2M"
) -> list:
    """
    批量种子探索：同一Prompt，不同随机种子，生成多张对比图

    参数:
        prompt: 正向提示词
        negative_prompt: 反向提示词
        count: 生成数量（2-6张）
    返回:
        list of dict: [{image, seed, label, success, error}, ...]
    """
    import random
    results = []
    for i in range(min(count, 6)):
        seed = random.randint(1, 2_147_483_647)
        result = generate_image(
            prompt=prompt,
            negative_prompt=negative_prompt,
            width=width,
            height=height,
            steps=steps,
            cfg_scale=cfg_scale,
            sampler=sampler,
            seed=seed
        )
        result["label"] = f"方案{i+1} (Seed:{result['seed']})"
        results.append(result)

    return results
