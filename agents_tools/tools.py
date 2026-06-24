from langchain.tools import tool
from datetime import datetime
from typing import Literal
import os

BLOCKED_IMPORTS = ["os", "sys", "subprocess", "shutil", "socket", "requests"]

@tool
def run_python(code: str) -> str:
    """
    Executa código Python em sandbox e retorna o output.
    
    Para ver os resultados NUNCA esqueça de utilizar o print().
    """
    print("run_python")
    print("===============")
    print(f"{code}")
    print("===============")
    
    import subprocess, sys
    
    for modulo in BLOCKED_IMPORTS:
        if f"import {modulo}" in code or f"from {modulo}" in code:
            return f"Erro: import '{modulo}' não permitido no sandbox."
        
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
        f"""
        Lê UMA skill específica. Chame apenas UMA VEZ por assunto.
        Não chame novamente se já leu a skill nesta conversa.
        Disponíveis: {available_skills}, ...
        """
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
        
    return read_skills

TOOLS = {
    "actual_date_and_hours": actual_date_and_hours,
    "run_python": run_python,
    "read_skills": create_read_skills
}