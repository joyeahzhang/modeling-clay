import json
import ollama

# ==========================================
# 1. 导入所有工具（函数 + Schema）
# ==========================================
from calculate import calculate, CALCULATE_TOOL_SCHEMA
from search import search, SEARCH_TOOL_SCHEMA

# ==========================================
# 2. 注册工具：将函数映射到字典，方便根据名字动态调用
# ==========================================
AVAILABLE_TOOLS = {
    "calculate": calculate,
    "search": search,
}

# 将所有工具的 Schema 组装成列表（ollama.chat 的 tools 参数需要列表）
tools_schema = [CALCULATE_TOOL_SCHEMA, SEARCH_TOOL_SCHEMA]

# ==========================================
# 3. 核心：手搓 ReAct 控制循环 (The Loop)
# ==========================================
def run_react_agent(user_question: str):
    print(f"🚀 用户提问: {user_question}\n")

    # 初始化对话历史（维持上下文）
    messages = [
        {
            "role": "system",
            "content": (
                "你是一个具备工具调用能力的 ReAct 智能体。\n"
                "你拥有以下工具：\n"
                "1. calculate - 当需要进行数学计算时使用\n"
                "2. search - 当需要查询实时信息或你不确定的事实性问题时使用\n"
                "请根据用户的问题，判断是否需要调用工具，并给出准确的回答。"
            ),
        },
        {"role": "user", "content": user_question},
    ]

    max_steps = 5  # 防止死循环的保险机制
    step = 0

    while step < max_steps:
        step += 1
        print(f"--- 🔄 【第 {step} 轮循环开始】 ---")

        # 让模型思考下一步行动（传入对话历史和可选工具）
        response = ollama.chat(
            model="qwen2.5:7b",
            messages=messages,
            tools=tools_schema,
        )

        # 将模型的回复记录到上下文中（非常重要，必须让模型记住自己说过什么）
        assistant_message = response["message"]
        messages.append(assistant_message)

        # 检查模型是否需要调用工具
        if assistant_message.get("tool_calls"):
            for tool_call in assistant_message["tool_calls"]:
                tool_name = tool_call["function"]["name"]
                tool_args = tool_call["function"]["arguments"]

                print(f"🤖 模型 Thought: 判定需要调用工具。")
                print(f"🛠️ 模型 Action -> 准备执行工具: 【{tool_name}】，参数: {tool_args}")

                # 在本地执行真实的 Python 代码
                if tool_name in AVAILABLE_TOOLS:
                    tool_output = AVAILABLE_TOOLS[tool_name](**tool_args)
                else:
                    tool_output = f"错误: 找不到工具 {tool_name}"

                print(f"👁️ 系统 Observation -> 工具返回结果: {tool_output}\n")

                # 关键：把工具的执行结果（Observation）作为新的一轮消息喂回给模型
                # 注意：role 必须是 'tool'
                messages.append({"role": "tool", "content": tool_output})

            # 因为调用了工具，模型需要结合 Observation 再次思考，继续 while 循环
            continue

        else:
            # 如果模型没有提出 tool_calls，说明它已经得出了最终答案
            print(f"🏁 模型最终回答 (Final Answer):")
            print(assistant_message["content"])
            break

    else:
        print("❌ 达到了最大循环步数，Agent 强行终止。")


# ==========================================
# 4. 测试运行
# ==========================================
if __name__ == "__main__":
    # 测试一个综合性问题，可能同时用到搜索和计算
    run_react_agent(
        "今天的AAPL股票多少钱一股？ 如果用2000美元买AAPL股票，能买多少股？"
    )