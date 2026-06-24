import json
import os
from datetime import datetime
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

MEMORY_PATH = "memory/recent_memory.json"

def _load_file() -> dict:
    if not os.path.exists(MEMORY_PATH):
        return {"chats": [], "memory": {}}
    with open(MEMORY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
    
def _save_file(data: dict):
    os.makedirs(os.path.dirname(MEMORY_PATH), exist_ok=True)
    with open(MEMORY_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        
def load_last_chat() -> list:
    data = _load_file()
    if not data["chats"]:
        return []
    last = data["chats"][-1]["messages"]
    return _deserialize(last)

def save_chat(history: list):
    data = _load_file()
    messages = _serialize(history)
    chat = {
        "id": datetime.now().strftime("%Y-%m-%d_%H-%M"),
        "messages": messages
    }
    
    now = datetime.now().strftime("%Y-%m-%d")
    if data["chats"] and data["chats"][-1]["id"].startswith(now):
        data["chats"][-1] = chat
    else:
        data["chats"].append(chat)
    
    _save_file(data)
    
def load_memory() -> dict:
    return _load_file().get("memory", {})

def save_memory(key: str, value):
    data = _load_file()
    data["memory"][key] = value
    _save_file(data)

def _serialize(history: list) -> list:
    messages = []
    for msg in history:
        if isinstance(msg, SystemMessage):
            continue
        elif isinstance(msg, HumanMessage):
            messages.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            messages.append({"role": "assistant", "content": msg.content})

    return messages

def _deserialize(messages: list) -> list:
    result = []
    for msg in messages:
        if msg["role"] == "user":
            result.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            result.append(AIMessage(content=msg["content"]))
    
    return result