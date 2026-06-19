import json
import subprocess
import sys
import os
import requests
from dotenv import load_dotenv

# 加载本地环境配置
load_dotenv()
OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.getenv("MODEL_NAME", "qwen:7b")

class MCPClient:
    def __init__(self):
        # 启动MCP服务子进程
        self.proc = subprocess.Popen(
            [sys.executable, "tools/base_tool.py"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True
        )
        self.req_id = 1

    def send_request(self, method: str, params: dict = None):
        req_data = json.dumps({
            "jsonrpc": "2.0",
            "id": self.req_id,
            "method": method,
            "params": params or {}
        }) + "\n"
        self.proc.stdin.write(req_data)
        self.proc.stdin.flush()
        self.req_id += 1
        return json.loads(self.proc.stdout.readline())

    def list_tools(self):
        return self.send_request("tools/list")

    def call_tool(self, tool_name: str, args: dict):
        return self.send_request("tools/call", {"name": tool_name, "arguments": args})

# 读取三段提示词
def load_prompt(file_path: str):
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

# Ollama 本地模型调用封装
def ollama_chat(messages, tools=None):
    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False
    }
    if tools:
        payload["tools"] = tools
    resp = requests.post(f"{OLLAMA_URL}/api/chat", json=payload)
    return resp.json()

def main():
    client = MCPClient()
    # 加载分层提示词
    sys_prompt = load_prompt("prompts/system_prompt.txt")
    cot_prompt = load_prompt("prompts/cot_examples.txt")
    ref_prompt = load_prompt("prompts/reflection_prompt.txt")
    # 获取MCP工具列表
    tool_response = client.list_tools()
    tool_list = tool_response["result"]["tools"]
    print("=== MCP 加载完成的工具 ===")
    for t in tool_list:
        print(f"- {t['name']}：{t['description']}")
    print("=====================\n输入问题对话，输入 exit 结束程序\n")

    chat_messages = [{"role": "system", "content": f"{sys_prompt}\n{cot_prompt}"}]
    while True:
        user_input = input("你：")
        if user_input.strip().lower() == "exit":
            client.proc.terminate()
            break
        chat_messages.append({"role": "user", "content": user_input})
        # 调用本地Ollama模型
        llm_res = ollama_chat(chat_messages, tools=tool_list)
        msg = llm_res["message"]
        # 判断是否需要调用工具
        if "tool_calls" in msg and msg["tool_calls"]:
            for call in msg["tool_calls"]:
                fn_info = call["function"]
                tool_result = client.call_tool(fn_info["name"], json.loads(fn_info["arguments"]))
                # 把工具返回结果送入对话上下文
                chat_messages.append({
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "name": fn_info["name"],
                    "content": json.dumps(tool_result["result"], ensure_ascii=False)
                })
            # 二次生成最终回答，附加反思校验提示
            final_res = ollama_chat(chat_messages + [{"role":"system","content":ref_prompt}])
            answer = final_res["message"]["content"]
        else:
            answer = msg["content"]
        print(f"AI：{answer}\n")
        chat_messages.append({"role": "assistant", "content": answer})

if __name__ == "__main__":
    main()