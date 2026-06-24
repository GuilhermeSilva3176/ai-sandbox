from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage, AIMessage
from agents_tools.sys_prompt import SYS_PROMPT
from agents_tools.tools import TOOLS
from helpers import remove_emojis

llm_model = ChatOllama(model="qwen3:8b", think=False, num_ctx=16384)
llm = llm_model.bind_tools(list(TOOLS.values()))

# por enquanto histórico apenas local temporário.
historico = [SystemMessage(content=SYS_PROMPT)]
TOKEN_LIMIT = 15000

tokens = {"entrada": 0, "saida": 0}

def summarize_history():
    total = tokens["entrada"] + tokens["saida"]
    if total < TOKEN_LIMIT * 0.75:
        return
    
    old_messages = historico[1: -4]
    if not old_messages:
        return
    
    resume_response = llm_model.invoke([
        SystemMessage(content="Resuma a conversa abaixo de forma concisa, preservando fatos, nomes e decisões importantes. Máximo 200 palavras."),
        HumanMessage(content=str(old_messages))
    ])
    
    del historico[1: -4]
    historico.insert(1, AIMessage(content=f"[Resumo da conversa anterior: {resume_response.content}]"))
    
    tokens["entrada"] = 0
    tokens["saida"] = 0

def chat(mensagem):
    historico.append(HumanMessage(content=mensagem))
    
    while True:
        response = llm.invoke(historico)
        
        if response.usage_metadata:
            tokens["entrada"] += response.usage_metadata.get("input_tokens", 0)
            tokens["saida"] += response.usage_metadata.get("output_tokens", 0)
        
        clean_content = remove_emojis(response.content)
        historico.append(AIMessage(content=clean_content))
        
        if not response.tool_calls:
            return clean_content
        
        for tool_call in response.tool_calls:
            tool_fn = TOOLS[tool_call["name"]]
            result = tool_fn.invoke(tool_call["args"])
            historico.append(ToolMessage(
                content=str(result),
                tool_call_id=tool_call["id"]
            ))

while True:
    entrada = input("Você: ")
    if entrada.lower() in ["sair", "exit", "quit"]:
        break
    
    if entrada.lower() == "/tokens":
        total = tokens["entrada"] + tokens["saida"]
        print(f"Entrada : {tokens['entrada']}")
        print(f"Saida   : {tokens['saida']}")
        print(f"Total   : {total} / {TOKEN_LIMIT}")
        print(f"Uso     : {round(total / TOKEN_LIMIT * 100)}%")
        continue
    
    if entrada.lower() == "/summarize":
        summarize_history()
        print("[Histórico sumarizado]")
        continue
    
    print(f"Assistente: {chat(entrada)}\n")