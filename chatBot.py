import openai
from openai import OpenAI
from google.colab import userdata
import os
import random
import datetime
import time
import PyPDF2

def extrair_texto_pdf(caminho_arquivo):
    texto = ""
    try:
        with open(caminho_arquivo, 'rb') as arquivo:
            leitor = PyPDF2.PdfReader(arquivo)
            for pagina in leitor.pages:
                texto += pagina.extract_text() or ""
        return texto
    except Exception as e:
        return f"Erro ao ler {caminho_arquivo}: {e}"

# Extraindo contexto dos documentos fornecidos para alimentar a IA
contexto_desafio = extrair_texto_pdf('documents\EV CHALLENGE GOODWE+FIAP 2026.pdf')
contexto_tecnico = extrair_texto_pdf('documents\GW_HCA-G2_Datasheet-PT.pdf')
contexto_apresentacao = extrair_texto_pdf('documents\Apresentação Challenge FIAP4+GoodWe 2026 (1).pdf')

print("Contexto extraído com sucesso dos PDFs!")
# ============================================================
# OPENAI CONFIG
# ============================================================
os.environ["OPENAI_API_KEY"] = userdata.get('OPENAI_API_KEY')
client = OpenAI()

# ============================================================
# SIMULAÇÃO DE TELEMETRIA DINÂMICA
# ============================================================
def obter_status_carregamento():
    temp = random.randint(32, 58)
    status = "Normal"
    if temp > 50:
        status = "Alerta: Temperatura Elevada"
    elif temp > 55:
        status = "Crítico: Redução de Potência Ativa (Derating)"

    return {
        "id_carregador": "GW-HCA-01",
        "potencia_atual": "22 kW",
        "bateria_atual": f"{random.randint(20, 85)}%",
        "tempo_estimado_80": f"{random.randint(15, 45)} minutos",
        "energia_consumida": f"{random.uniform(5.5, 25.0):.2f} kWh",
        "custo_atual": f"R$ {random.uniform(10.0, 50.0):.2f}",
        "status_operacional": status,
        "temperatura_dispositivo": f"{temp}°C"
    }

# ============================================================
# SYSTEM PROMPT
# ============================================================
contexto_tecnico_str = contexto_tecnico[:2000] if 'contexto_tecnico' in globals() else ""
contexto_desafio_str = contexto_desafio[:2000] if 'contexto_desafio' in globals() else ""
contexto_completo = f"CONTEXTO TÉCNICO: {contexto_tecnico_str} \n DESAFIO: {contexto_desafio_str}"

msgs = [{
    "role": "system",
    "content": f"Você é a Clara, assistente da Raios Center Charger. \nSe o usuário for GESTOR e pedir um RELATÓRIO, use tópicos e dados técnicos. \nSempre baseie suas respostas no contexto técnico fornecido (HCA G2, DLM, Solar, Proteções). \nSe o usuário encerrar, use 'Sessão encerrada'.\n{contexto_completo}"
}]

# ============================================================
# INTERAÇÃO INICIAL
# ============================================================
print("\n[Raios Center Charger - Clara v1.2]")
nome = input("Nome: ")
print("\n1 - Motorista | 2 - Gestor")
tipo = "cliente" if input("> ") == "1" else "gestor"
print(f"\nOlá, {nome}. Como posso ajudar?")

# ============================================================
# LOOP DE CONVERSA
# ============================================================
while True:
    pergunta = input("> ")

    if pergunta.lower() in ["sair", "fim", "encerrar", "obrigado", "tchau"]:
        print("\nClara: Sessão encerrada.")
        break

    telemetria = obter_status_carregamento()
    data_atual = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
    input_ia = f"[DATA: {data_atual}] [TELEMETRIA: {telemetria}] Usuário {tipo}: {pergunta}"

    msgs.append({"role": "user", "content": input_ia})

    completion = client.chat.completions.create(model="gpt-4o-mini", messages=msgs)
    resposta = completion.choices[0].message.content
    print(f"\nClara: {resposta}")
    msgs.append({"role": "assistant", "content": resposta})

    if "sessão encerrada" in resposta.lower():
        break

    print("\nAlgo mais?")