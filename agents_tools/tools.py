from langchain.tools import tool
from datetime import datetime
from typing import Literal
import os

BLOCKED_IMPORTS = ["os", "sys", "subprocess", "shutil", "socket", "requests"]

def _inject_print(code: str) -> str:
    lines = code.strip().split('\n')
    last = lines[-1].strip()
    
    if (
        last
        and not last.startswith("print")
        and not last.startswith("#")
        and not last.startswith("if")
        and not last.startswith("for")
        and not last.startswith("while")
        and not last.startswith("def")
        and not last.startswith("class")
        and "=" not in last
    ):
        lines[-1] = f"print({last})"
        
    return '\n'.join(lines)

@tool
def run_python(code: str) -> str:
    """
    Executa código Python em sandbox e retorna o output.
    Use print() para ver resultados intermediários.
    """
    import subprocess, sys
    
    for modulo in BLOCKED_IMPORTS:
        if f"import {modulo}" in code or f"from {modulo}" in code:
            return f"Erro: import '{modulo}' não permitido no sandbox."

    code = _inject_print(code)
        
    print("run_python")
    print("===============")
    print(f"{code}")
    print("===============")
    
    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=10
        )
        return (result.stdout or result.stderr or "Sem output.")[:2000]
    except subprocess.TimeoutExpired:
        return "Erro: timeout de 10 segundos atingido."

@tool
def actual_date_and_hours(only_date: Literal[True, False]) -> str:
    """
    Retorna a data e/ou hora atual da máquina do usuário.
    Use only_date=True quando o usuário quiser apenas a data.
    Use only_date=False quando quiser data e hora.
    """
    print("actual_date_and_hours")
    now = datetime.now()
    response = {}

    if only_date is False:
        response["horario"] = now.time().strftime("%H:%M")
    
    response["data"] = now.date().strftime("%d/%m/%Y")
    
    if len(response) > 1:
        return (
            f"data: {response.get("data")}\n"
            f"horario: {response.get("horario")}"
        )
    
    if len(response) == 1:
        return f"data: {response.get("data")}"
    
    return "Ops, ocorreu algum erro seria interessante tentar depois."

def _list_skills() -> str:
    if not os.path.exists("skills"):
        return "nenhuma"
    
    skills = [f.replace(".txt", "") for f in os.listdir("skills") if f.endswith(".txt")]
    return ", ".join(skills) if skills else "nenhuma"

def create_read_skills():
    available_skills = _list_skills()

    @tool
    def read_skills(name: str) -> str:
        """placeholder"""
        print("read_skills")
        path_to_skills = os.path.join("skills", f"{name}.txt")
        
        if not os.path.exists(path_to_skills):
            active_skills = [
                f.replace(".txt", "")
                for f in os.listdir("skills")
                if f.endswith(".txt")
            ]
            return f"Skill '{name}' não encontrada. Disponíveis: {active_skills}" 
        
        with open(path_to_skills, "r", encoding="utf-8") as f:
            return f.read()
        
    read_skills.__doc__ = f"""
    Lê UMA skill específica. Chame apenas UMA VEZ por assunto.
    Não chame novamente se já leu a skill nesta conversa.
    Disponíveis: {available_skills}, ...
    """
    return read_skills

TOOLS = {
    "actual_date_and_hours": actual_date_and_hours,
    "run_python": run_python,
    "read_skills": create_read_skills()
}