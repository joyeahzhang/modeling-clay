"""
calculate.py - 供大模型调用的计算工具

学习要点：
1. 将工具函数和它的 Schema 描述放在同一个文件中，便于管理
2. 每个工具文件导出两样东西：函数本身 + Schema 字典
"""


# ==========================================
# 定义计算函数（工具的核心实现）
# ==========================================
def calculate(expression: str) -> str:
    """
    执行基础数学运算的工具。

    参数:
        expression (str): 合法的 Python 数学表达式，如 '2 + 2'

    返回:
        str: 计算结果的文本描述
    """
    try:
        # 安全起见，实际生产不建议直接用 eval，这里仅做教学演示
        result = eval(expression)
        return f"计算结果是: {result}"
    except Exception as e:
        return f"计算出错: {str(e)}"


# ==========================================
# 工具的 JSON Schema 描述（告诉大模型这个工具怎么用）
# ==========================================
CALCULATE_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "calculate",
        "description": "当需要计算复杂的数学题、乘除法、幂运算等时使用。",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "合法的 Python 数学表达式，例如: '123 * 456' 或者是 '2**10'",
                }
            },
            "required": ["expression"],
        },
    },
}


# ==========================================
# 测试代码：直接运行此文件时执行
# ==========================================
if __name__ == "__main__":
    print("🧮 测试计算工具...\n")

    test_expr = "142857 / 7"
    print(f"计算表达式: {test_expr}")
    print("-" * 40)
    result = calculate(test_expr)
    print(result)
