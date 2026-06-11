"""
AI-Character-Studio — AI角色概念设计工作台
Gradio 三Tab界面：Prompt工坊 | 角色生成 | 作品库
支持多种艺术风格：动漫、写实、游戏原画、赛博朋克、水墨古风等
"""
import os
import json
import gradio as gr
from PIL import Image

from config import (
    SD_API_BASE, GALLERY_DIR,
    DEFAULT_STEPS, DEFAULT_CFG_SCALE, DEFAULT_WIDTH, DEFAULT_HEIGHT, DEFAULT_SAMPLER
)
from prompt_engine import expand_prompt, manual_prompt, generate_character_lore, manual_lore
from image_gen import check_sd_connection, generate_image, generate_with_style, generate_expressions, generate_seed_exploration
from gallery import save_artwork, get_gallery, delete_artwork, get_gallery_count, init_gallery

# 初始化
os.makedirs(GALLERY_DIR, exist_ok=True)
init_gallery()

# ==================== API Key 持久化 ====================
SETTINGS_FILE = "settings.json"


def load_api_key() -> str:
    """从本地文件加载已保存的 API Key"""
    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("api_key", "")
    except:
        pass
    return ""


def save_api_key(api_key: str, remember: bool) -> str:
    """保存或清除 API Key 到本地文件"""
    if remember and api_key.strip():
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump({"api_key": api_key.strip()}, f)
            return "✅ API Key 已保存，下次启动自动加载"
        except Exception as e:
            return f"❌ 保存失败: {e}"
    else:
        # 清除已保存的key
        try:
            if os.path.exists(SETTINGS_FILE):
                os.remove(SETTINGS_FILE)
        except:
            pass
        return ""


def on_remember_key(api_key: str, remember: bool):
    """checkbox 勾选时保存，取消勾选时清除"""
    return save_api_key(api_key, remember)

# 全局状态：暂存最近一次生成的图片（用于"保存到作品库"）
current_image = None
current_result = None


# ==================== Tab1: Prompt工坊 ====================

def on_expand(user_input: str, api_key: str):
    """点击扩写按钮"""
    if not user_input or not user_input.strip():
        return "", "", "", "❌ 请输入角色描述"

    # 有API key走DeepSeek，没有走离线规则模板
    if api_key and api_key.strip():
        result = expand_prompt(user_input, api_key.strip())
    else:
        result = manual_prompt(user_input)

    if not result["success"]:
        return "", "", "", f"❌ {result['error']}"

    status = "✅ 扩写完成！(DeepSeek)" if (api_key and api_key.strip()) else "✅ 扩写完成！(离线模板)"
    return (
        result["structured"],
        result["english_prompt"],
        result["negative_prompt"],
        status
    )


def copy_to_tab2(english_prompt: str, negative_prompt: str):
    """将扩写结果带到Tab2"""
    return english_prompt, negative_prompt, "📋 提示词已带入「角色生成」标签页"


# ==================== Tab2: 角色生成 ====================

def on_generate_single(english_prompt, negative_prompt, width, height, steps, cfg_scale, sampler, seed):
    """单张生成"""
    global current_image, current_result

    if not english_prompt or not english_prompt.strip():
        return None, "", "❌ 请先填写正向提示词"

    seed_val = int(seed) if seed and seed != -1 else -1
    result = generate_image(
        prompt=english_prompt,
        negative_prompt=negative_prompt or "",
        width=int(width),
        height=int(height),
        steps=int(steps),
        cfg_scale=float(cfg_scale),
        sampler=sampler,
        seed=seed_val
    )

    if not result["success"]:
        return None, [], f"❌ {result['error']}"

    current_image = result["image"]
    current_result = result
    info = f"✅ 生成成功！Seed: {result['seed']} | 点击下方「保存到作品库」保存"
    return result["image"], [], info


def on_generate_style(english_prompt, negative_prompt, style):
    """风格生成"""
    global current_image, current_result

    if not english_prompt or not english_prompt.strip():
        return None, f"❌ 请先填写正向提示词"

    result = generate_with_style(
        prompt=english_prompt,
        negative_prompt=negative_prompt or "",
        style=style
    )

    if not result["success"]:
        return None, f"❌ {result['error']}"

    current_image = result["image"]
    current_result = result
    return result["image"], f"✅ 风格「{style}」生成成功！Seed: {result['seed']}"


def on_generate_expressions(english_prompt, negative_prompt, count):
    """表情差分生成"""
    global current_image, current_result

    if not english_prompt or not english_prompt.strip():
        return [], "❌ 请先填写正向提示词"

    results = generate_expressions(
        prompt=english_prompt,
        negative_prompt=negative_prompt or "",
        count=int(count)
    )

    images = []
    msgs = []
    for r in results:
        if r["success"]:
            images.append((r["image"], r["label"]))
            msgs.append(f"{r['label']}: Seed={r['seed']}")
        else:
            msgs.append(f"{r['label']}: ❌ {r['error']}")

    if images:
        current_image = results[0]["image"]
        current_result = results[0]
    return images, "\n".join(msgs)


def on_save_to_gallery(structured_prompt, english_prompt, negative_prompt, style, label):
    """保存当前图片到作品库"""
    global current_image, current_result

    if current_image is None:
        return "❌ 请先生成一张图片", str(get_gallery_count())

    seed = current_result.get("seed", -1) if current_result else -1
    save_artwork(
        image=current_image,
        prompt=english_prompt or "",
        negative_prompt=negative_prompt or "",
        seed=seed,
        structured_prompt=structured_prompt or "",
        style=style or "",
        label=label or ""
    )
    count = get_gallery_count()
    return f"✅ 已保存到作品库！当前共 {count} 件作品", str(count)


# ==================== 追加功能：角色人设生成 ====================

def on_generate_lore(user_input: str, api_key: str):
    """点击生成角色人设按钮"""
    if not user_input or not user_input.strip():
        return "❌ 请先在左侧输入角色描述"

    if api_key and api_key.strip():
        result = generate_character_lore(user_input, api_key.strip())
    else:
        result = manual_lore(user_input)

    if not result["success"]:
        return f"❌ {result['error']}"

    status = "✅ 人设生成完成！(DeepSeek)" if (api_key and api_key.strip()) else "✅ 人设生成完成！(离线模板)"
    return result["lore_text"]


# ==================== 追加功能：批量种子探索 ====================

def on_seed_exploration(english_prompt, negative_prompt, count):
    """批量种子探索"""
    if not english_prompt or not english_prompt.strip():
        return [], "❌ 请先填写正向提示词"

    results = generate_seed_exploration(
        prompt=english_prompt,
        negative_prompt=negative_prompt or "",
        count=int(count)
    )

    images = []
    msgs = []
    for r in results:
        if r["success"]:
            images.append((r["image"], r["label"]))
            msgs.append(f"{r['label']} ✅")
        else:
            msgs.append(f"{r['label']}: ❌ {r['error']}")

    return images, "\n".join(msgs)


def check_connection():
    """检测SD连接状态"""
    result = check_sd_connection()
    if result["connected"]:
        return f"🟢 SD WebUI 已连接 ({SD_API_BASE})"
    return f"🔴 {result['error']}"


# ==================== Tab3: 作品库 ====================

def refresh_gallery():
    """刷新作品库展示"""
    gallery = get_gallery(limit=30)
    # 返回图片列表和HTML表格
    images = []
    table_rows = []
    for item in gallery:
        img_path = item.get("filepath", "")
        if os.path.exists(img_path):
            images.append((img_path, f"Seed:{item.get('seed','?')} | {item.get('label','')} {item.get('style','')}"))
            table_rows.append([
                item.get("time_str", ""),
                item.get("style", ""),
                item.get("label", ""),
                str(item.get("seed", "")),
                item.get("prompt", "")[:100] + "...",
                item.get("id", "")
            ])
    return images, table_rows, f"共 {len(gallery)} 件作品"


def on_delete(selected_rows, table_data):
    """删除选中的作品"""
    if not selected_rows or not table_data:
        return refresh_gallery()

    # selected_rows 是选中的行索引列表
    for idx in selected_rows:
        if idx < len(table_data):
            artwork_id = table_data[idx][5]  # id 在第5列
            delete_artwork(artwork_id)

    return refresh_gallery()


def on_show_detail(evt: gr.SelectData, table_data):
    """点击作品库中的图片查看详情"""
    if not table_data or evt.index >= len(table_data):
        return "", "", "", ""
    row = table_data[evt.index]
    artwork_id = row[5]
    gallery = get_gallery(limit=100)
    for item in gallery:
        if item.get("id") == artwork_id:
            return (
                item.get("structured_prompt", item.get("prompt", "")),
                item.get("prompt", ""),
                item.get("negative_prompt", ""),
                f"Seed: {item.get('seed','')} | 风格: {item.get('style','')} | 标签: {item.get('label','')} | {item.get('time_str','')}"
            )
    return "", "", "", ""


# ==================== 主界面 ====================

def create_ui():
    theme = gr.themes.Soft(
        primary_hue="violet",
        secondary_hue="purple",
        neutral_hue="slate",
    )

    with gr.Blocks(title="AI-Character-Studio") as app:
        gr.Markdown("""
        # 🎨 AI-Character-Studio — AI角色概念设计工作台
        面向游戏角色、动漫人物、插画角色等跨风格概念设计场景，结合 Stable Diffusion 图像生成与大语言模型，实现 **Prompt智能扩写 → 角色人设生成 → 多风格批量出图 → 作品库管理** 的完整设计辅助工作流。
        """)

        # SD 连接状态
        with gr.Row():
            sd_status = gr.Textbox(label="🖥️ SD WebUI 连接状态", value=check_connection(), interactive=False)

        # ==================== Tab1: Prompt工坊 ====================
        with gr.Tab("📝 Prompt工坊"):
            gr.Markdown("### 输入简单角色描述，AI 自动扩写为专业 Stable Diffusion 提示词")

            with gr.Row():
                with gr.Column(scale=1):
                    api_key_input = gr.Textbox(
                        label="DeepSeek API Key (选填)",
                        placeholder="sk-... (留空则使用离线模板)",
                        type="password",
                        value=load_api_key()
                    )
                    remember_checkbox = gr.Checkbox(
                        label="💾 记住 API Key（保存到本地，下次自动加载）",
                        value=bool(load_api_key())
                    )
                    user_input = gr.Textbox(
                        label="角色描述",
                        placeholder="例如：白毛红瞳女剑士，古风长裙，手持长剑",
                        lines=3
                    )
                    with gr.Row():
                        expand_btn = gr.Button("✨ 智能扩写", variant="primary", size="lg")
                        copy_btn = gr.Button("📋 带到生成页", variant="secondary")

                with gr.Column(scale=2):
                    structured_output = gr.Textbox(
                        label="【结构化提示词】",
                        lines=12,
                        interactive=True
                    )
                    with gr.Row():
                        eng_prompt_output = gr.Textbox(
                            label="英文提示词 (SD Prompt)",
                            lines=3,
                            interactive=True
                        )
                        neg_prompt_output = gr.Textbox(
                            label="反向提示词 (Negative)",
                            lines=3,
                            interactive=True
                        )

            expand_status = gr.Textbox(label="状态", interactive=False)

            expand_btn.click(
                fn=on_expand,
                inputs=[user_input, api_key_input],
                outputs=[structured_output, eng_prompt_output, neg_prompt_output, expand_status]
            )

            # copy_btn 的事件绑定移到了 Tab2 定义之后（跨 Tab 引用 gen_prompt）

            # API Key 记忆：勾选时保存，取消时清除
            remember_checkbox.change(
                fn=on_remember_key,
                inputs=[api_key_input, remember_checkbox],
                outputs=[expand_status]
            )
            # API Key 内容变更时，如果已勾选则自动更新保存
            api_key_input.change(
                fn=lambda key, rem: save_api_key(key, rem),
                inputs=[api_key_input, remember_checkbox],
                outputs=[expand_status]
            )

            # ---- 角色人设生成 ----
            gr.Markdown("---")
            gr.Markdown("### 📋 角色人设生成")
            gr.Markdown("基于同一角色描述，AI 自动生成完整人物设定档案（姓名、性格、背景故事、能力、台词等）")

            with gr.Row():
                lore_btn = gr.Button("📋 生成角色人设", variant="primary", size="lg")
            lore_output = gr.Textbox(
                label="【角色设定档案】",
                lines=14,
                interactive=True
            )

            lore_btn.click(
                fn=on_generate_lore,
                inputs=[user_input, api_key_input],
                outputs=[lore_output]
            )

        # ==================== Tab2: 角色生成 ====================
        with gr.Tab("🎨 角色生成"):
            gr.Markdown("### 连接本地 Stable Diffusion 生成角色图片")

            with gr.Row():
                with gr.Column(scale=1):
                    with gr.Group():
                        gr.Markdown("**提示词设置**")
                        gen_prompt = gr.Textbox(
                            label="正向提示词 (Prompt)",
                            lines=4,
                            placeholder="masterpiece, best quality, 1girl, ..."
                        )
                        gen_neg_prompt = gr.Textbox(
                            label="反向提示词 (Negative)",
                            lines=2,
                            value="lowres, bad anatomy, bad hands, cropped, worst quality"
                        )

                    with gr.Group():
                        gr.Markdown("**生成参数**")
                        with gr.Row():
                            gen_width = gr.Dropdown(
                                label="宽度",
                                choices=[512, 768, 896, 1024, 1152],
                                value=DEFAULT_WIDTH,
                                interactive=True
                            )
                            gen_height = gr.Dropdown(
                                label="高度",
                                choices=[512, 768, 896, 1024, 1152],
                                value=DEFAULT_HEIGHT,
                                interactive=True
                            )
                        with gr.Row():
                            gen_steps = gr.Slider(
                                label="采样步数",
                                minimum=10, maximum=50, value=DEFAULT_STEPS, step=1
                            )
                            gen_cfg = gr.Slider(
                                label="CFG Scale",
                                minimum=1.0, maximum=15.0, value=DEFAULT_CFG_SCALE, step=0.5
                            )
                        gen_sampler = gr.Dropdown(
                            label="采样器",
                            choices=["DPM++ 2M", "DPM++ SDE", "DPM++ 2M SDE", "Euler a", "Euler", "DPM++ 2S a", "DPM++ 3M SDE", "UniPC", "DDIM"],
                            value=DEFAULT_SAMPLER
                        )
                        gen_seed = gr.Number(label="Seed (-1=随机)", value=-1, precision=0)

                    gr.Markdown("---")
                    gen_single_btn = gr.Button("🎨 生成角色立绘", variant="primary", size="lg")

                    gr.Markdown("---")
                    gr.Markdown("**快速风格选择**")
                    style_choices = ["日系赛璐璐", "赛博朋克", "水墨古风", "厚涂写实", "Q版可爱"]
                    gen_style_dropdown = gr.Dropdown(
                        label="选择风格",
                        choices=style_choices,
                        value="日系赛璐璐"
                    )
                    gen_style_btn = gr.Button("🖌️ 按风格生成", variant="secondary")

                    gen_count = gr.Dropdown(
                        label="表情数量",
                        choices=[2, 4, 6],
                        value=4
                    )
                    gen_expr_btn = gr.Button("😊 生成表情差分", variant="secondary")

                with gr.Column(scale=1):
                    gen_image_output = gr.Image(label="生成结果", type="pil", height=400)
                    gen_status = gr.Textbox(label="生成状态", interactive=False)

                    with gr.Row():
                        save_label = gr.Textbox(label="标签（可选）", placeholder="如：初版、表情-开心")
                        save_style = gr.Textbox(label="风格标记", value="日系赛璐璐")
                    save_btn = gr.Button("💾 保存到作品库", variant="secondary")
                    gallery_count_display = gr.Textbox(
                        label="作品库数量",
                        value=str(get_gallery_count()),
                        interactive=False
                    )

            # 表情差分结果
            gr.Markdown("### 表情差分结果")
            expr_gallery = gr.Gallery(label="表情差分", columns=4, height=300)
            expr_status = gr.Textbox(label="差分生成状态", interactive=False)

            # 事件绑定
            gen_single_btn.click(
                fn=on_generate_single,
                inputs=[gen_prompt, gen_neg_prompt, gen_width, gen_height, gen_steps, gen_cfg, gen_sampler, gen_seed],
                outputs=[gen_image_output, expr_gallery, gen_status]
            )

            gen_style_btn.click(
                fn=on_generate_style,
                inputs=[gen_prompt, gen_neg_prompt, gen_style_dropdown],
                outputs=[gen_image_output, gen_status]
            )

            gen_expr_btn.click(
                fn=on_generate_expressions,
                inputs=[gen_prompt, gen_neg_prompt, gen_count],
                outputs=[expr_gallery, expr_status]
            )

            save_btn.click(
                fn=on_save_to_gallery,
                inputs=[structured_output, gen_prompt, gen_neg_prompt, save_style, save_label],
                outputs=[gen_status, gallery_count_display]
            )

            # ---- 批量种子探索 ----
            gr.Markdown("---")
            gr.Markdown("### 🔀 批量种子探索")
            gr.Markdown("同一Prompt + 不同随机种子，一键生成多个变体方案，方便对比筛选最佳效果")

            with gr.Row():
                seed_count = gr.Dropdown(
                    label="生成数量",
                    choices=[2, 3, 4, 6],
                    value=4
                )
                seed_explore_btn = gr.Button("🔀 批量探索", variant="primary")

            seed_gallery = gr.Gallery(label="种子探索结果", columns=4, height=350)
            seed_status = gr.Textbox(label="探索状态", interactive=False)

            seed_explore_btn.click(
                fn=on_seed_exploration,
                inputs=[gen_prompt, gen_neg_prompt, seed_count],
                outputs=[seed_gallery, seed_status]
            )

        # --- 跨Tab事件绑定（因引用Tab2组件，需在所有组件定义之后） ---
        copy_btn.click(
            fn=copy_to_tab2,
            inputs=[eng_prompt_output, neg_prompt_output],
            outputs=[gen_prompt, gen_neg_prompt, expand_status]
        )

        # ==================== Tab3: 作品库 ====================
        with gr.Tab("📁 作品库") as gallery_tab:
            gr.Markdown("### 管理你的生成作品")

            with gr.Row():
                refresh_btn = gr.Button("🔄 刷新作品库", variant="primary")
                delete_btn = gr.Button("🗑️ 删除选中作品", variant="stop")

            gallery_status = gr.Textbox(label="作品统计", interactive=False)

            with gr.Row():
                with gr.Column(scale=3):
                    gallery_display = gr.Gallery(
                        label="作品列表",
                        columns=5,
                        height=500,
                        allow_preview=True,
                        selected_index=0
                    )

                with gr.Column(scale=2):
                    gr.Markdown("**选中作品的详情**")
                    detail_prompt = gr.Textbox(label="结构化提示词", lines=6, interactive=False)
                    detail_eng = gr.Textbox(label="英文提示词", lines=3, interactive=False)
                    detail_neg = gr.Textbox(label="反向提示词", lines=2, interactive=False)
                    detail_info = gr.Textbox(label="参数信息", interactive=False)

            # 内部存储表格数据（用 State 维护）
            table_state = gr.State([])

            # 切换到作品库时自动刷新
            gallery_tab.select(
                fn=refresh_gallery,
                inputs=[],
                outputs=[gallery_display, table_state, gallery_status]
            )

            refresh_btn.click(
                fn=refresh_gallery,
                inputs=[],
                outputs=[gallery_display, table_state, gallery_status]
            )

            delete_btn.click(
                fn=on_delete,
                inputs=[gallery_display, table_state],
                outputs=[gallery_display, table_state, gallery_status]
            )

            gallery_display.select(
                fn=on_show_detail,
                inputs=[table_state],
                outputs=[detail_prompt, detail_eng, detail_neg, detail_info]
            )

        gr.Markdown("""
        ---
        ### 使用说明
        1. **启动 SD WebUI**：在你的 SD WebUI 启动脚本中添加 `--api` 参数，确保 WebUI 在 `http://127.0.0.1:7860` 运行
        2. **Prompt扩写 + 角色人设**：在Tab1输入角色描述（支持各类风格：动漫、写实、古风、赛博朋克等），点击按钮生成结构化Prompt和完整角色设定档案
        3. **多风格生成 + 种子探索**：在Tab2调整参数，支持单张立绘、多风格切换、表情差分、批量种子探索四种生成模式
        4. **保存管理**：满意作品一键保存到作品库，可随时回顾参数和删除
        """)

    return app, theme


if __name__ == "__main__":
    app, theme = create_ui()
    app.launch(share=False, inbrowser=True, theme=theme)
