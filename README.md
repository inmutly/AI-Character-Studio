# 🎨 AI-Character-Studio — AI角色概念设计工作台

面向游戏角色、动漫人物、插画角色等跨风格概念设计场景，结合 **Stable Diffusion + DeepSeek 大模型** 打造的一站式角色设计辅助工具。支持 Prompt 智能扩写、角色人设生成、多风格出图、表情差分、批量种子探索、作品库管理等完整工作流。

> 本项目为 AI 期末课程作业，聚焦大模型在创意设计领域的应用。

---

## 功能概览

| 功能 | 说明 |
|------|------|
| 📝 **Prompt 智能扩写** | 输入简短角色描述 → DeepSeek 大模型自动扩写为包含画风、光影、构图、细节的结构化提示词 |
| 📋 **角色人设生成** | 基于同一角色描述，LLM 自动生成完整人物设定档案（姓名、性格、背景故事、能力、台词） |
| 🎨 **多风格生成** | 同角色一键切换日系赛璐璐/赛博朋克/水墨古风/厚涂写实/Q版可爱 5 种画风 |
| 😊 **表情差分生成** | 同角色批量生成开心、害羞、惊讶、傲娇等 6 种表情变体 |
| 🔀 **批量种子探索** | 同一 Prompt + 不同随机种子，一键生成多个变体方案供对比筛选 |
| 📁 **作品库管理** | 图片与 Prompt、Seed、风格参数自动关联保存，支持浏览和二次生成 |

---

## 安装与运行

### 环境要求

- Python 3.9+
- Stable Diffusion WebUI（本地已安装并支持 API）
- DeepSeek API Key（可选，用于 Prompt 扩写和角色人设生成）

### 安装步骤

```bash
# 1. 克隆项目
git clone <your-repo-url>
cd AI-Character-Studio

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动 Stable Diffusion WebUI（确保开启 API）
# 在 webui-user.bat 中设置 COMMANDLINE_ARGS=--api，然后启动

# 4. 运行项目
python main.py
```

浏览器访问 `http://127.0.0.1:7861` 即可使用。

---

## 使用流程

1. **Tab1 - Prompt工坊**：输入角色描述（如"白发红瞳女剑士，古风长裙"），点击「智能扩写」获得结构化提示词，点击「生成角色人设」获得完整角色档案
2. **Tab2 - 角色生成**：四种生成模式——单张立绘、多风格切换、表情差分、批量种子探索
3. **Tab2 - 保存作品**：满意后点击「保存到作品库」
4. **Tab3 - 作品库**：浏览历史作品，查看详情，删除不满意的作品

---

## 项目结构

```
AI-Character-Studio/
├── main.py              # Gradio 主界面（三Tab，五个功能入口）
├── config.py            # 配置文件（API地址、默认参数、Prompt模板、人设模板）
├── prompt_engine.py     # LLM 模块（Prompt扩写 + 角色人设生成 + 离线降级）
├── image_gen.py         # SD 模块（txt2img + 风格/表情 + 批量种子探索）
├── gallery.py           # 作品库管理（JSON索引 + PNG存储）
├── output/              # 生成图片存储目录
│   └── gallery.json     # 作品索引文件
├── requirements.txt     # Python依赖
├── README.md            # 本文件
└── 项目报告.md          # 课程项目报告
```

---

## 技术栈

| 组件 | 技术 |
|------|------|
| 前端框架 | Gradio 4.x |
| 大语言模型 | DeepSeek-Chat (via OpenAI SDK) |
| 图像生成 | Stable Diffusion WebUI API (SDXL) |
| 图像处理 | Pillow |
| 数据存储 | JSON + 本地文件系统 |

---

## API 配置说明

- **SD WebUI**：默认连接 `http://127.0.0.1:7860`，可在 `config.py` 中修改
- **DeepSeek API**：在 Tab1 界面中输入 API Key，或留空使用离线模板模式（人设和Prompt均可离线使用）
- DeepSeek API 获取地址：https://platform.deepseek.com/

---

## 支持的风格类型

项目设计为通用角色设计平台，不限于特定画风。预设风格包括：

| 风格 | 适用场景 |
|------|----------|
| 日系赛璐璐 | 动漫角色、视觉小说、手游立绘 |
| 赛博朋克 | 科幻游戏、赛博题材概念设计 |
| 水墨古风 | 国风游戏、仙侠题材角色 |
| 厚涂写实 | 3A游戏原画、影视概念设计 |
| Q版可爱 | 休闲游戏、Q版周边设计 |

用户也可在 Prompt 中自定义任意其他风格（油画、像素风、美式漫画等），模型均可兼容。

---

## 注意事项

- 请确保 SD WebUI 启动时添加了 `--api` 参数，否则无法调用 API
- 本项目默认适配 SDXL 模型（推荐分辨率 1024×1024）
- DeepSeek API Key 仅用于 LLM 相关功能，不传则走离线规则模板，不影响图像生成功能
