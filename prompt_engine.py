"""
Prompt 智能扩写模块
使用 DeepSeek API 将简短角色描述扩写为结构化 SD 提示词
"""
import json
from openai import OpenAI
from config import DEEPSEEK_API_BASE, DEEPSEEK_MODEL, PROMPT_TEMPLATE, LORE_TEMPLATE


def expand_prompt(user_input: str, api_key: str) -> dict:
    """
    调用 DeepSeek API 扩写 prompt

    参数:
        user_input: 用户输入的简单角色描述，如"白毛红瞳女剑士"
        api_key: DeepSeek API Key

    返回:
        dict: {
            "structured": "结构化的中文扩写",
            "english_prompt": "英文SD提示词",
            "negative_prompt": "英文反向提示词",
            "success": True/False,
            "error": "错误信息"
        }
    """
    if not api_key:
        return {
            "structured": "",
            "english_prompt": "",
            "negative_prompt": "",
            "success": False,
            "error": "请先填写 DeepSeek API Key"
        }

    if not user_input.strip():
        return {
            "success": False,
            "error": "请输入角色描述"
        }

    try:
        client = OpenAI(
            api_key=api_key,
            base_url=DEEPSEEK_API_BASE
        )

        prompt_text = PROMPT_TEMPLATE.format(user_input=user_input)

        response = client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=[
                {"role": "system", "content": "你是一个专业的Stable Diffusion Prompt工程师，擅长为二次元角色设计生成高质量提示词。"},
                {"role": "user", "content": prompt_text}
            ],
            temperature=0.8,
            max_tokens=2000
        )

        full_text = response.choices[0].message.content.strip()

        # 解析返回结果
        english_prompt = ""
        negative_prompt = ""

        for line in full_text.split("\n"):
            if line.startswith("ENGLISH_PROMPT:"):
                english_prompt = line.replace("ENGLISH_PROMPT:", "").strip()
            elif line.startswith("NEGATIVE_PROMPT:"):
                negative_prompt = line.replace("NEGATIVE_PROMPT:", "").strip()

        # 如果没有解析到英文提示词，用全文
        if not english_prompt:
            english_prompt = full_text

        return {
            "structured": full_text,
            "english_prompt": english_prompt,
            "negative_prompt": negative_prompt or "lowres, bad anatomy, bad hands, cropped, worst quality",
            "success": True,
            "error": ""
        }

    except Exception as e:
        return {
            "structured": "",
            "english_prompt": "",
            "negative_prompt": "",
            "success": False,
            "error": f"API调用失败: {str(e)}"
        }


def manual_prompt(user_input: str) -> dict:
    """
    离线模式：不用API，用规则模板手动组装一个prompt
    保证没API key也能演示
    """
    template = f"""【角色描述】{user_input}，精致的面部特征，生动的表情
【画风】日系赛璐璐风格，干净的线条，平涂上色
【构图】角色全身立绘，动态姿势，画面正中央
【光影】柔和的正面光，轻微阴影，干净的画面
【色彩】以角色主题色为主，辅以互补色
【细节】精致的服饰纹理，流畅的发丝，精致的眼睛高光，纤细的手指
【背景】简洁的渐变背景，突出角色主体"""
    english = f"masterpiece, best quality, 1girl, {user_input}, solo, full body, dynamic pose, anime style, cel shading, clean lines, soft lighting, gradient background, detailed clothes, detailed eyes"
    negative = "lowres, bad anatomy, bad hands, missing fingers, extra fingers, cropped, jpeg artifacts, signature, watermark, text, worst quality, low quality, normal quality, ugly, deformed, blurry"

    return {
        "structured": template,
        "english_prompt": english,
        "negative_prompt": negative,
        "success": True,
        "error": ""
    }


def generate_character_lore(user_input: str, api_key: str) -> dict:
    """
    调用 DeepSeek API 生成角色世界观/人设文本

    参数:
        user_input: 用户输入的简单角色描述
        api_key: DeepSeek API Key

    返回:
        dict: {
            "lore_text": "完整角色设定文本",
            "success": True/False,
            "error": "错误信息"
        }
    """
    if not api_key:
        return {
            "lore_text": "",
            "success": False,
            "error": "请先填写 DeepSeek API Key"
        }

    if not user_input.strip():
        return {"success": False, "error": "请输入角色描述", "lore_text": ""}

    try:
        client = OpenAI(api_key=api_key, base_url=DEEPSEEK_API_BASE)
        prompt_text = LORE_TEMPLATE.format(user_input=user_input)

        response = client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=[
                {"role": "system", "content": "你是一个资深游戏策划和世界观架构师，擅长为游戏角色设计完整的人物设定档案。"},
                {"role": "user", "content": prompt_text}
            ],
            temperature=0.9,
            max_tokens=2000
        )

        lore_text = response.choices[0].message.content.strip()
        return {"lore_text": lore_text, "success": True, "error": ""}

    except Exception as e:
        return {"lore_text": "", "success": False, "error": f"API调用失败: {str(e)}"}


def manual_lore(user_input: str) -> dict:
    """离线模式：用规则模板生成角色人设"""
    lore = f"""【姓名】未命名（基于描述：{user_input}）
【称号/别称】待定
【身份定位】冒险者 / 流浪者
【性格特征】
- 坚韧：面对困难从不退缩
- 善良：内心深处保持着纯真
- 孤傲：习惯独来独往
- 执着：对目标有着近乎偏执的追求
【背景故事】在一个充满奇幻与危险的世界中，这位角色踏上了属于自己的旅程。ta的过去充满谜团，每一次战斗都在寻找自我存在的意义。旅途中结识的伙伴与敌人，共同编织成ta命运的交响曲。
【所属世界观】奇幻冒险世界
【能力/技能】
- 基础剑术 / 格斗技巧
- 元素感知力
- 战术分析能力
- 生存技能
【外貌特征】{user_input}，身形修长，目光坚定，着装实用而不失个性
【代表台词】"我的路，自己走。" """
    return {"lore_text": lore, "success": True, "error": ""}
