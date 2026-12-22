import json
from openai import OpenAI
from core.config import API_KEY, BASE_URL, MODEL_NAME, MAX_STEPS
from core.tools import TOOLS, TOOL_MAP

# 初始化 DeepSeek 客户端
client = OpenAI(api_key=API_KEY, base_url=BASE_URL)


def run_match_agent(resume_path: str, jd_path: str, max_steps: int = MAX_STEPS, on_step=None):
    """运行 ReAct 循环，返回 (最终分析报告, 工具调用轨迹列表)"""
    system_prompt = (
        "你是一位资深 AI Agent 技术面试官兼 HR 专家。"
        "你必须先调用 read_file 读取候选人简历和岗位 JD，并调用 search_kb 查询本地评分标准，"
        "然后结合评分标准，输出一份结构清晰的 Markdown 匹配分析报告，包含："
        "1. 综合匹配度打分（百分制）与结论；2. 核心优势（结合简历亮点）；"
        "3. 明显短板与风险点；4. 针对性的面试追问建议或简历优化建议。"
    )

    user_prompt = (
        f"请帮我分析这份简历和岗位 JD 的匹配度。\n"
        f"- 简历路径：{resume_path}\n"
        f"- JD 路径：{jd_path}\n"
        f"请严格按流程先读取两个文件，再查询内部评分标准，最后给出详细报告。"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    trace_logs = []

    for step in range(1, max_steps + 1):
        if on_step:
            on_step(f"🧠 **Step {step}**：Agent 正在思考下一步行动...")

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=TOOLS
        )
        msg = response.choices[0].message
        messages.append(msg)

        if not msg.tool_calls:
            if on_step:
                on_step("✍️ 信息收集完毕，已生成最终匹配报告！")
            return msg.content, trace_logs

        for tool_call in msg.tool_calls:
            func_name = tool_call.function.name
            try:
                args = json.loads(tool_call.function.arguments)
                if on_step:
                    on_step(f"🔧 **Step {step}** 正在调用 `{func_name}`，参数：`{args}`")
                result = TOOL_MAP[func_name](**args)
            except Exception as e:
                args = tool_call.function.arguments
                result = f"工具执行出错：{str(e)}"
                if on_step:
                    on_step(f"⚠️ **Step {step}** 调用 `{func_name}` 报错，已触发自愈：{e}")

            trace_logs.append(f"**Step {step}** 调用 `{func_name}`，参数：`{args}`")
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

    return "⚠️ 已达到最大思考步数，分析未完成，请重试。", trace_logs