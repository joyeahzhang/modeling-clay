"""
search.py - 供大模型调用的搜索工具

学习要点：
1. import 语句：导入 Python 标准库中的模块
2. 函数定义：def 关键字、参数类型注解、返回值类型注解
3. 异常处理：try/except 结构
4. 字符串操作：f-string 格式化
5. JSON 解析：将网络返回的文本转为 Python 字典
"""

# ==========================================
# 导入需要的标准库模块
# ==========================================
import urllib.request   # 用于发送 HTTP 请求（Python 内置，无需安装）
import urllib.parse     # 用于对 URL 参数进行编码
import json            # 用于解析 JSON 格式的数据


# ==========================================
# 定义搜索函数（这就是"工具"的核心实现）
# ==========================================
def search(query: str) -> str:
    """
    使用 DuckDuckGo 即时回答 API 搜索信息。

    参数:
        query (str): 用户想要搜索的关键词或问题

    返回:
        str: 搜索结果的摘要文本

    知识点讲解:
        - `query: str` 是"类型注解"，告诉别人这个参数应该传字符串
        - `-> str` 表示这个函数会返回一个字符串
        - 这些注解不会影响运行，但能提高代码可读性
    """
    try:
        # --- 第1步：构造请求 URL ---
        # urllib.parse.urlencode 会把字典转成 URL 参数格式
        # 例如: {"q": "Python"} -> "q=Python"
        params = urllib.parse.urlencode({
            "q": query,        # 搜索关键词
            "format": "json",  # 要求返回 JSON 格式
            "no_html": "1",    # 不要 HTML 标签
            "skip_disambig": "1"  # 跳过歧义页面
        })
        url = f"https://api.duckduckgo.com/?{params}"

        # --- 第2步：发送 HTTP GET 请求 ---
        # urllib.request.Request 创建一个请求对象
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "MiniAgent/1.0"}  # 设置请求头，模拟浏览器
        )
        # urlopen 发送请求并获取响应，timeout=10 表示最多等10秒
        with urllib.request.urlopen(request, timeout=10) as response:
            # .read() 读取响应内容（bytes类型）
            # .decode("utf-8") 将 bytes 转为字符串
            data = response.read().decode("utf-8")

        # --- 第3步：解析 JSON 响应 ---
        # json.loads() 将 JSON 字符串转为 Python 字典
        result = json.loads(data)

        # --- 第4步：从结果中提取有用信息 ---
        # DuckDuckGo API 返回的字段说明：
        #   - "Abstract": 摘要文本
        #   - "AbstractSource": 摘要来源
        #   - "RelatedTopics": 相关话题列表
        
        # 优先使用摘要信息
        if result.get("Abstract"):
            source = result.get("AbstractSource", "未知来源")
            return f"搜索结果（来源: {source}）：{result['Abstract']}"

        # 如果没有摘要，尝试从相关话题中提取信息
        related_topics = result.get("RelatedTopics", [])
        if related_topics:
            # 取前3个相关话题
            summaries = []
            for i, topic in enumerate(related_topics[:3], start=1):
                # 每个 topic 可能有 "Text" 字段
                text = topic.get("Text", "")
                if text:
                    summaries.append(f"{i}. {text}")

            if summaries:
                return "搜索到以下相关信息：\n" + "\n".join(summaries)

        # 如果什么都没找到
        return f"抱歉，没有找到关于 '{query}' 的相关信息。请尝试换个关键词搜索。"

    except urllib.error.URLError as e:
        # 网络错误（如无法连接、超时等）
        return f"搜索失败（网络错误）：{str(e)}"
    except json.JSONDecodeError:
        # JSON 解析失败
        return "搜索失败：无法解析返回的数据"
    except Exception as e:
        # 其他未预料到的错误
        return f"搜索失败（未知错误）：{str(e)}"


# ==========================================
# 工具的 JSON Schema 描述（告诉大模型这个工具怎么用）
# ==========================================
SEARCH_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "search",
        "description": "当需要查询实时信息、百科知识、或者回答你不确定的事实性问题时，使用此搜索工具。",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "要搜索的关键词或问题，例如: '什么是量子计算' 或 'Python 最新版本'",
                }
            },
            "required": ["query"],
        },
    },
}


# ==========================================
# 测试代码：直接运行此文件时执行
# ==========================================
if __name__ == "__main__":
    # __name__ == "__main__" 的含义：
    # 当你直接运行 `python search.py` 时，这里的代码会执行
    # 当别的文件 import search 时，这里的代码不会执行

    print("🔍 测试搜索工具...\n")

    # 测试搜索
    test_query = "今天深圳的天气怎么样？"
    print(f"搜索关键词: {test_query}")
    print("-" * 40)
    result = search(test_query)
    print(result)
