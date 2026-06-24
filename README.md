# AI-Sandbox

Chatbot local com suporte a tools, skills e terminal Python sandbox. Roda 100% offline usando Ollama e LangChain.

## Pré-requisitos

### 1. Python 3.11 ou 3.12
Baixe em [python.org](https://www.python.org/downloads/).

> Evite Python 3.14 — algumas dependências ainda não têm suporte completo.

### 2. Ollama
Baixe e instale em [ollama.com](https://ollama.com).

Após instalar, baixe o modelo:
```bash
ollama pull qwen3:8b
```

Confirme que o serviço está rodando:
```bash
ollama list
```

---

## Instalação

### 1. Clone o repositório
```bash
git clone https://github.com/seu-usuario/ai-sandbox.git
cd ai-sandbox
```

### 2. Crie e ative a venv
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / Mac
python -m venv venv
source venv/bin/activate
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

---

## Como rodar

Com a venv ativa e o Ollama rodando:

```bash
python main.py
```

---

## Comandos disponíveis

| Comando | Descrição |
|---|---|
| `/tokens` | Mostra o uso de tokens da conversa atual |
| `/summarize` | Resume o histórico para liberar contexto |
| `sair` / `exit` / `quit` | Encerra o programa |

---

## Estrutura do projeto

```
ai-sandbox/
├── main.py               # loop principal e lógica do chat
├── requirements.txt
├── agents_tools/
│   ├── __init__.py
│   ├── tools.py          # tools disponíveis para o modelo
│   └── sys_prompt.py     # personalidade e regras do assistente
├── helpers/
│   ├── __init__.py
│   └── format_text.py    # utilitários de formatação
└── skills/               # arquivos .txt com instruções por domínio
```

---

## Adicionando skills

Crie um arquivo `.txt` na pasta `skills/` e reinicie o programa. O modelo irá detectá-la automaticamente.

Formato sugerido:
```
SKILL: NOME

Contexto: quando esta skill deve ser usada

Regras:
1. instrução clara e direta
2. ...

Formato de saída: como o modelo deve responder
```

---

## Modelo padrão

O projeto usa `qwen3:8b` por padrão. Para trocar, edite a linha em `main.py`:

```python
llm_model = ChatOllama(model="qwen3:8b", think=False, num_ctx=16384)
```

Outros modelos compatíveis com tools que cabem em 8GB de VRAM:

| Modelo | Comando |
|---|---|
| Llama 3.1 8B | `ollama pull llama3.1:8b` |
| Mistral 7B | `ollama pull mistral` |
| DeepSeek R1 8B | `ollama pull deepseek-r1:8b` |