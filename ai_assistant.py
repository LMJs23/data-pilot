
import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from metrics import (
    receita_total,
    quantidade_pedidos,
    ticket_medio,
    clientes_unicos,
    taxa_cancelamento
)

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

MODEL = os.getenv("MODEL_NAME", "openrouter/free")


# Ferramentas disponíveis para a IA
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "receita_total",
            "description": "Calcula a receita total dos pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "quantidade_pedidos",
            "description": "Informa a quantidade de pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "ticket_medio",
            "description": "Calcula o ticket médio dos pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "clientes_unicos",
            "description": "Calcula a quantidade de clientes únicos com pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "taxa_cancelamento",
            "description": "Calcula a porcentagem de pedidos cancelados.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]


def responder_pergunta(pergunta, df):

    if not os.getenv("OPENROUTER_API_KEY"):
        return "Configure sua chave da API do OpenRouter no arquivo .env."

    funcoes = {
        "receita_total": receita_total,
        "quantidade_pedidos": quantidade_pedidos,
        "ticket_medio": ticket_medio,
        "clientes_unicos": clientes_unicos,
        "taxa_cancelamento": taxa_cancelamento
    }

    mensagens = [
        {
            "role": "system",
            "content": (
                "Você é o assistente do Data Pilot, "
                "um painel de análise de vendas. "
                "Responda sempre em português. "
                "Utilize as ferramentas disponíveis para "
                "consultar os números. Nunca invente métricas. "
                "Se não houver dados suficientes, informe isso."
            )
        },
        {
            "role": "user",
            "content": pergunta
        }
    ]

    try:
        for tentativa in range(4):

            resposta = client.chat.completions.create(
                model=MODEL,
                messages=mensagens,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0
            )

            mensagem = resposta.choices[0].message
            mensagens.append(mensagem)

            if not mensagem.tool_calls:
                return mensagem.content or "Não consegui gerar uma resposta."

            for chamada in mensagem.tool_calls:

                nome = chamada.function.name
                argumentos = json.loads(
                    chamada.function.arguments or "{}"
                )

                if nome not in funcoes:
                    resultado = {"erro": "Ferramenta não permitida."}
                elif argumentos:
                    resultado = {"erro": "Parâmetros inesperados."}
                else:
                    resultado = funcoes[nome](df)

                mensagens.append({
                    "role": "tool",
                    "tool_call_id": chamada.id,
                    "content": json.dumps(
                        {"resultado": resultado},
                        ensure_ascii=False
                    )
                })

        return "Não foi possível concluir a consulta."

    except Exception as erro:
        return f"Erro ao consultar a inteligência artificial: {erro}"
