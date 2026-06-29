import json
import ollama

from search import search, SEARCH_TOOL_SCHEMA


AVAILABLE_TOOLS = {
    "search": search
}

# ==========================================
# 核心：手搓 ReAct 控制循环 (The Loop)
# ==========================================
def run_react_agent(user_question: str):
    print(f"🚀 用户提问: {user_question}\n")
    
    # 初始化对话历史（维持上下文）
    messages = [
        {"role": "system", "content": "你是一个一个问答助手，你能够根据用户的问题给出准确的答案。如果用户提问2022年以后的问题，你需要调用search工具进行实时检索，根据结果进行回答。"},
        {"role": "user", "content": user_question}
    ]
    
    max_steps = 5  # 防止死循环的保险机制
    step = 0
    
    while step < max_steps:
        step += 1
        print(f"--- 🔄 【第 {step} 轮循环开始】 ---")
        
        # 让模型思考下一步行动（传入对话历史和可选工具）
        response = ollama.chat(
            model='qwen2.5:7b',
            messages=messages,
            tools=[SEARCH_TOOL_SCHEMA]
        )
        
        # 将模型的回复记录到上下文中（非常重要，必须让模型记住自己说过什么）
        assistant_message = response['message']
        messages.append(assistant_message)

        # 检查模型是否需要调用工具
        if assistant_message.get('tool_calls'):
            for tool_call in assistant_message['tool_calls']:
                tool_name = tool_call['function']['name']
                tool_args = tool_call['function']['arguments']
                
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
                messages.append({
                    "role": "tool",
                    "content": tool_output
                })
            
            # 因为调用了工具，模型需要结合 Observation 再次思考，继续 while 循环
            continue
            
        else:
            # 如果模型没有提出 tool_calls，说明它已经得出了最终答案
            print(f"🏁 模型最终回答 (Final Answer):")
            print(assistant_message['content'])
            break
            
    else:
        print("❌ 达到了最大循环步数，Agent 强行终止。")

# ==========================================
# 4. 测试运行
# ==========================================
if __name__ == "__main__":
    # 测试一个需要多步、或者需要计算器才能做对的问题
    run_react_agent("2024年巴黎奥运会的乒乓球男单冠军是谁？")