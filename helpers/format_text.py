import re

def remove_emojis(texto: str) -> str:
    return re.sub(r'[^\w\s\.,!?;:\-\(\)\[\]{}\'"\/\\@#\n]', '', texto, flags=re.UNICODE)