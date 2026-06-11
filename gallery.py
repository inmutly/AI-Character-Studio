"""
作品库管理模块
将生成的图片与参数关联保存，支持浏览和回看
"""
import json
import os
import time
from typing import Optional
from PIL import Image
from config import GALLERY_DIR, GALLERY_JSON


def init_gallery() -> list:
    """初始化作品库，返回作品列表"""
    os.makedirs(GALLERY_DIR, exist_ok=True)
    if not os.path.exists(GALLERY_JSON):
        with open(GALLERY_JSON, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False)
        return []
    try:
        with open(GALLERY_JSON, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except:
        return []


def save_artwork(
    image: Image.Image,
    prompt: str,
    negative_prompt: str,
    seed: int,
    structured_prompt: str = "",
    style: str = "",
    label: str = ""
) -> Optional[dict]:
    """
    保存一张作品到作品库

    参数:
        image: PIL Image 对象
        prompt: 英文正向提示词
        negative_prompt: 英文反向提示词
        seed: 随机种子
        structured_prompt: 中文结构化提示词
        style: 使用的风格名称
        label: 标签（如表情名称）

    返回:
        dict: 保存的作品记录
    """
    os.makedirs(GALLERY_DIR, exist_ok=True)

    # 生成唯一文件名
    timestamp = int(time.time() * 1000)
    filename = f"{timestamp}_seed{seed}.png"
    filepath = os.path.join(GALLERY_DIR, filename)

    # 保存图片
    image.save(filepath, "PNG")

    # 创建记录
    record = {
        "id": str(timestamp),
        "filename": filename,
        "filepath": filepath,
        "prompt": prompt,
        "negative_prompt": negative_prompt,
        "structured_prompt": structured_prompt,
        "seed": seed,
        "style": style,
        "label": label,
        "timestamp": timestamp,
        "time_str": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(timestamp / 1000))
    }

    # 更新 JSON 索引
    gallery = init_gallery()
    gallery.append(record)
    with open(GALLERY_JSON, "w", encoding="utf-8") as f:
        json.dump(gallery, f, ensure_ascii=False, indent=2)

    return record


def get_gallery(limit: int = 50) -> list:
    """获取作品库列表（按时间倒序）"""
    gallery = init_gallery()
    gallery.sort(key=lambda x: x.get("timestamp", 0), reverse=True)
    return gallery[:limit]


def delete_artwork(artwork_id: str) -> bool:
    """删除指定作品"""
    gallery = init_gallery()
    for item in gallery:
        if item.get("id") == artwork_id:
            # 删除图片文件
            filepath = item.get("filepath", "")
            if os.path.exists(filepath):
                os.remove(filepath)
            # 从列表中移除
            gallery.remove(item)
            with open(GALLERY_JSON, "w", encoding="utf-8") as f:
                json.dump(gallery, f, ensure_ascii=False, indent=2)
            return True
    return False


def get_gallery_count() -> int:
    """获取作品总数"""
    return len(init_gallery())
