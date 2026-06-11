"""
AI-Character-Studio 配置文件
- SD WebUI 连接设置
- DeepSeek API 设置
"""

# ============ Stable Diffusion WebUI API ============
# 确保已启动 SD WebUI 并开启 API: 启动时加 --api 参数
SD_API_BASE = "http://127.0.0.1:7860"
SD_TXT2IMG_URL = f"{SD_API_BASE}/sdapi/v1/txt2img"
SD_OPTIONS_URL = f"{SD_API_BASE}/sdapi/v1/options"
SD_SAMPLERS_URL = f"{SD_API_BASE}/sdapi/v1/samplers"

# 默认生成参数（适配 SDXL 模型）
DEFAULT_STEPS = 25
DEFAULT_CFG_SCALE = 7.0
DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 1024
DEFAULT_SAMPLER = "DPM++ 2M"

# ============ DeepSeek API ============
# DeepSeek API 地址（兼容 OpenAI SDK）
DEEPSEEK_API_BASE = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-chat"

# ============ 作品库 ============
GALLERY_DIR = "output"
GALLERY_JSON = "output/gallery.json"

# ============ Prompt 扩写模板 ============
PROMPT_TEMPLATE = """你是一个专业的二次元角色设计Prompt工程师。请将用户输入的简单角色描述，扩写成可用于Stable Diffusion生成高质量角色立绘的结构化提示词。

要求：
1. 输出必须包含以下标签，按顺序排列：
   【角色描述】具体的人物外观细节
   【画风】日系赛璐璐/厚涂/半厚涂/水墨风 等
   【构图】半身像/全身立绘/头像特写，角色在画面中央
   【光影】侧光/柔光/逆光/戏剧光
   【色彩】主色调和配色方案
   【细节】服饰纹理、发型、配饰、表情特征
   【背景】纯色背景/渐变/简单场景
2. 最后输出一行英文提示词（用于SD生成），格式：ENGLISH_PROMPT: ...
3. 同时输出一行英文反向提示词，格式：NEGATIVE_PROMPT: ...

用户输入的角色描述是：{user_input}"""

# ============ 角色世界观生成模板 ============
LORE_TEMPLATE = """你是一个资深游戏策划和世界观架构师。请根据用户输入的角色描述，为该角色生成一套完整的人物设定档案。

要求输出以下内容（使用中文）：

【姓名】为角色起一个符合其背景的名字
【称号/别称】角色的称号、绰号或江湖名号
【身份定位】角色在故事/游戏中的身份（如：流浪剑客、学院首席法师、暗影刺客等）
【性格特征】3-4个核心性格特点，每个用一句话描述
【背景故事】150-200字的角色背景故事，包括出身、关键经历、动机
【所属世界观】角色所处的世界类型（如：仙侠修真世界、赛博朋克都市、蒸汽朋克王国、现代都市异能等）
【能力/技能】3-4项核心能力或战斗技能
【外貌特征】基于用户描述，细化补充的外貌细节
【代表台词】一句符合角色性格的经典台词

用户输入的角色描述是：{user_input}"""
