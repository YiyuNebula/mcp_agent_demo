import os
import requests

# 工具1：读取本地文本文件
def read_local_file(file_path: str) -> str:
    if not os.path.exists(file_path):
        return f"错误：文件 {file_path} 不存在"
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        return f"文件内容：\n{content}"
    except UnicodeDecodeError:
        return "错误：文件编码非utf-8，读取失败"
    except Exception as e:
        return f"文件读取异常：{str(e)}"

# 工具2：查询城市天气
def get_city_weather(city_name: str) -> str:
    url = f"http://wttr.in/{city_name}?format=j1"
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code != 200:
            return f"错误：城市 {city_name} 查询失败，状态码 {resp.status_code}"
        data = resp.json()
        temp = data["current_condition"][0]["temp_C"]
        desc = data["current_condition"][0]["weatherDesc"][0]["value"]
        return f"{city_name} 当前温度：{temp}℃，天气：{desc}"
    except requests.exceptions.Timeout:
        return "错误：天气接口请求超时"
    except Exception as e:
        return f"天气查询异常：{str(e)}"

# 在MCP服务注册两个工具
from mcp_server.server import mcp_server
mcp_server.register_tool(
    name="read_file",
    desc="读取本地utf-8编码的文本文件，输入文件路径返回全部内容",
    handler=read_local_file
)
mcp_server.register_tool(
    name="get_weather",
    desc="查询指定城市实时天气，输入城市中文名，返回温度与天气描述",
    handler=get_city_weather
)

# 服务启动入口
if __name__ == "__main__":
    from mcp_server.server import mcp_server
    mcp_server.run_stdio()