from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage, AIMessage
from agents_tools.sys_prompt import SYS_PROMPT
from agents_tools.tools import TOOLS
from helpers import remove_emojis, load_last_chat, save_chat

llm_model = ChatOllama(model="qwen3:8b", think=False, num_ctx=16384)
llm = llm_model.bind_tools(list(TOOLS.values()))

TOKEN_LIMIT = 16384
tokens = {"input": 0, "output": 0}

history = [SystemMessage(content=SYS_PROMPT)]
last_chat = load_last_chat()
if last_chat:
    history.extend(last_chat)
    history.append(AIMessage(content="[Conversa anterior restaurada. Tenho acesso ao historico acima.]"))
    print(f"[{len(last_chat)} mensagens carregadas]")

def summarize_history():
    old_messages = history[1: -4]
    if not old_messages:
        print("[nada para sumarizar]")
        return
    
    resume_response = llm_model.invoke([
        SystemMessage(content="Resuma a conversa abaixo de forma concisa, preservando fatos, nomes e decisões importantes. Máximo 200 palavras."),
        HumanMessage(content=str(old_messages))
    ])
    
    del history[1: -4]
    history.insert(1, AIMessage(content=f"[Resumo da conversa anterior: {resume_response.content}]"))
    
    tokens["input"] = 0
    tokens["output"] = 0

def chat(mensagem):
    history.append(HumanMessage(content=mensagem))
    
    while True:
        response = llm.invoke(history)
        
        if response.usage_metadata:
            tokens["input"] += response.usage_metadata.get("input_tokens", 0)
            tokens["output"] += response.usage_metadata.get("output_tokens", 0)
        
        if not response.tool_calls:
            clean_content = remove_emojis(response.content)
            history.append(AIMessage(content=clean_content))
            save_chat(history)
            return clean_content
        
        history.append(AIMessage(
            content=remove_emojis(response.content),
            tool_calls=response.tool_calls
        ))
        
        for tool_call in response.tool_calls:
            tool_fn = TOOLS[tool_call["name"]]
            result = tool_fn.invoke(tool_call["args"])
            history.append(ToolMessage(
                content=str(result),
                tool_call_id=tool_call["id"]
            ))

while True:
    entrada = input("Você: ")
    if entrada.lower() in ["sair", "exit", "quit"]:
        save_chat(history)
        break
    
    if entrada.lower() == "/tokens":
        total = tokens["input"] + tokens["output"]
        print(f"Input : {tokens['input']}")
        print(f"Output   : {tokens['output']}")
        print(f"Total   : {total} / {TOKEN_LIMIT}")
        print(f"Usage     : {round(total / TOKEN_LIMIT * 100)}%")
        continue
    
    if entrada.lower() == "/summarize":
        summarize_history()
        print("[Histórico sumarizado]")
        continue
    
    print(f"Assistente: {chat(entrada)}\n")