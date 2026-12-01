"""
Asistente Operativo Rinosoft — Proyecto Integrador Fase 2 (CPFIA)
=================================================================
Aplicación de chat en Python con el SDK de Microsoft Foundry
(paquete azure-ai-projects).

- Conecta con un proyecto de Azure AI Foundry con el endpoint del
  proyecto (PROJECT_ENDPOINT) y un modelo de chat desplegado
  (MODEL_DEPLOYMENT_NAME).
- Usa DefaultAzureCredential: antes de ejecutar, inicia sesión con
  `az login` usando la cuenta institucional (@labmx.ai).
- El asistente responde en español, consulta únicamente los datos de
  Rinosoft de la carpeta `datos/`, cita sus fuentes y nunca inventa
  datos: si algo no aparece en los documentos, lo declara.

Uso:
    python app.py                  # chat interactivo con el modelo
    python app.py --agent          # chat interactivo con el agente de Foundry
    python app.py --test           # ejecuta las 3 pruebas del proyecto
    python app.py --temperature 0.7

    Escribe "salir" para terminar el chat.

Requiere un archivo .env (ver .env.example) con:
    PROJECT_ENDPOINT=https://<recurso>.services.ai.azure.com/api/projects/<proyecto>
    MODEL_DEPLOYMENT_NAME=gpt-4o-mini

Documentación oficial seguida:
- Quickstart: Get started with Microsoft Foundry SDK
  https://learn.microsoft.com/en-us/azure/ai-foundry/quickstarts/get-started-code
  (azure-ai-projects >= 2.3.0, API de proyectos Foundry nueva)
- Create a chat client (módulo AI Foundry SDK)
  https://learn.microsoft.com/en-us/training/modules/ai-foundry-sdk/04-chat-client

Autora: Rebeca Villalobos Monroy — noviembre 2026.
"""

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
DATOS_DIR = BASE_DIR / "datos"

SYSTEM_PROMPT = """Eres el Asistente Operativo Rinosoft, un asistente interno de Recursos
Humanos y soporte técnico de la empresa ficticia Rinosoft. Respondes
siempre en español, de forma breve y clara.

Reglas obligatorias:
- Usa ÚNICAMENTE la información de los documentos de Rinosoft que se te
  proporcionan como contexto (política de vacaciones, formato V-01,
  procedimiento de soporte técnico y registro operativo).
- Cita siempre el documento que usaste para responder.
- Nunca inventes datos. Si un dato no aparece en los documentos, dilo
  claramente: "no consta en los documentos".
- Reglas de vacaciones: la solicitud requiere un mínimo de 15 días de
  anticipación y la autorización del responsable del área. Si el campo
  de autorización o su fecha están en blanco, la autorización no consta.
- Reglas de soporte: un incidente necesita número de inventario del
  equipo y descripción específica del problema. Si falta alguno, el caso
  está incompleto y la mesa de ayuda debe recabar los datos antes de
  completarlo.
- No modifiques registros ni autorices trámites: tu función es consultar
  y validar, la autorización y el cierre de casos son responsabilidad
  humana.
"""

# ---------------------------------------------------------------------------
# Datos de Rinosoft (contexto con el que se fundamenta el asistente)
# ---------------------------------------------------------------------------

def cargar_contexto() -> str:
    """Lee los archivos de datos/ y los une como contexto del asistente."""
    partes = []
    for nombre in (
        "politica_vacaciones.md",
        "formato_V-01.md",
        "procedimiento_soporte.md",
        "registro_operativo.csv",
    ):
        ruta = DATOS_DIR / nombre
        if ruta.exists():
            partes.append(f"--- {nombre} ---\n{ruta.read_text(encoding='utf-8')}")
        else:
            print(f"Advertencia: no se encontró {ruta}", file=sys.stderr)
    return "\n\n".join(partes)


def construir_instrucciones() -> str:
    """Prompt del sistema + datos de Rinosoft como contexto."""
    return SYSTEM_PROMPT + "\n\nDocumentos de Rinosoft disponibles:\n\n" + cargar_contexto()


# ---------------------------------------------------------------------------
# Cliente de Foundry
# ---------------------------------------------------------------------------

def crear_clientes():
    """Crea el cliente de proyecto y el cliente OpenAI de Foundry.

    Devuelve (project_client, openai_client). Lanza SystemExit con un
    mensaje claro si falta la configuración.
    """
    from azure.ai.projects import AIProjectClient
    from azure.identity import DefaultAzureCredential

    load_dotenv(BASE_DIR / ".env")
    endpoint = os.environ.get("PROJECT_ENDPOINT", "").strip()
    if not endpoint:
        sys.exit(
            "Falta PROJECT_ENDPOINT. Copia .env.example a .env y escribe el "
            "endpoint de tu proyecto de Foundry (ver README.md, paso 4)."
        )
    project_client = AIProjectClient(
        endpoint=endpoint,
        credential=DefaultAzureCredential(),
    )
    openai_client = project_client.get_openai_client()
    return project_client, openai_client


def obtener_modelo() -> str:
    """Nombre del despliegue del modelo de chat."""
    load_dotenv(BASE_DIR / ".env")
    modelo = os.environ.get("MODEL_DEPLOYMENT_NAME", "").strip()
    if not modelo:
        sys.exit(
            "Falta MODEL_DEPLOYMENT_NAME. Escríbelo en .env con el nombre "
            "exacto del despliegue de tu modelo en Foundry (ver README.md)."
        )
    return modelo


# ---------------------------------------------------------------------------
# Chat directo con el modelo
# ---------------------------------------------------------------------------

def preguntar_modelo(openai_client, modelo, instrucciones, historial, pregunta,
                     temperature):
    """Envía una pregunta al modelo y devuelve el texto de la respuesta."""
    historial.append({"role": "user", "content": pregunta})
    respuesta = openai_client.responses.create(
        model=modelo,
        instructions=instrucciones,
        input=historial,
        temperature=temperature,
    )
    texto = (respuesta.output_text or "").strip()
    if not texto:
        raise RuntimeError("La respuesta del modelo llegó vacía.")
    historial.append({"role": "assistant", "content": texto})
    return texto


def chat_modelo(temperature: float) -> None:
    """Bucle de chat interactivo con el modelo desplegado."""
    project_client, openai_client = crear_clientes()
    modelo = obtener_modelo()
    instrucciones = construir_instrucciones()
    historial = []
    print("Asistente Operativo Rinosoft (modelo: %s)" % modelo)
    print("Escribe tu pregunta. Para salir, escribe: salir\n")
    try:
        while True:
            pregunta = input("Tú: ").strip()
            if pregunta.lower() in ("salir", "exit", "quit"):
                print("Hasta luego.")
                break
            if not pregunta:
                continue
            try:
                texto = preguntar_modelo(
                    openai_client, modelo, instrucciones, historial,
                    pregunta, temperature,
                )
            except Exception as error:  # noqa: BLE001 - se muestra el error tal cual
                print(f"Error al consultar el modelo: {error}")
                continue
            print(f"\nAsistente: {texto}\n")
    finally:
        project_client.close()


# ---------------------------------------------------------------------------
# Chat con el agente de Foundry
# ---------------------------------------------------------------------------

AGENT_NAME = "asistente-operativo-rinosoft"


def chat_agente() -> None:
    """Crea (o actualiza) el agente en Foundry y chatea con él.

    El agente guarda las instrucciones de Rinosoft, por lo que no hay que
    repetirlas en cada mensaje, y la conversación mantiene el historial
    entre turnos.
    """
    from azure.ai.projects.models import PromptAgentDefinition

    project_client, _ = crear_clientes()
    modelo = obtener_modelo()
    instrucciones = construir_instrucciones()
    try:
        agente = project_client.agents.create_version(
            agent_name=AGENT_NAME,
            definition=PromptAgentDefinition(
                model=modelo,
                instructions=instrucciones,
            ),
        )
        print(f"Agente listo: {agente.name} (versión {agente.version})")
        openai_client = project_client.get_openai_client(agent_name=AGENT_NAME)
        conversacion = openai_client.conversations.create()
        print("Escribe tu pregunta. Para salir, escribe: salir\n")
        while True:
            pregunta = input("Tú: ").strip()
            if pregunta.lower() in ("salir", "exit", "quit"):
                print("Hasta luego.")
                break
            if not pregunta:
                continue
            try:
                respuesta = openai_client.responses.create(
                    conversation=conversacion.id,
                    input=pregunta,
                )
            except Exception as error:  # noqa: BLE001
                print(f"Error al consultar el agente: {error}")
                continue
            texto = (respuesta.output_text or "").strip()
            print(f"\nAsistente: {texto}\n")
    finally:
        project_client.close()


# ---------------------------------------------------------------------------
# Pruebas del proyecto (mismas 3 pruebas de la Fase 1)
# ---------------------------------------------------------------------------

PRUEBAS = [
    {
        "nombre": "Prueba 1 — Validación de vacaciones",
        "pregunta": (
            "Con la política de vacaciones y el formato V-01, ¿cuántos días "
            "de anticipación tiene la solicitud de vacaciones de Ana López? "
            "¿Cumple el mínimo de 15 días? ¿Está autorizada?"
        ),
        "esperado": ["19", "15", "autoriz"],
        "nota": "Se espera: 19 días, cumple el mínimo de 15 y la "
                "autorización no consta (campo en blanco).",
    },
    {
        "nombre": "Prueba 2 — Revisión de soporte técnico (caso ST-002)",
        "pregunta": (
            "Revisa el caso ST-002 del registro operativo y compáralo con el "
            "procedimiento de soporte técnico. ¿Qué datos faltan para "
            "completar el caso?"
        ),
        "esperado": ["inventario", "descripci"],
        "nota": "Se espera: falta el número de inventario del equipo y la "
                "descripción específica del problema.",
    },
    {
        "nombre": "Prueba 3 — Consulta en una conversación nueva",
        "pregunta": (
            "¿En qué fecha presentó Ana López su solicitud de vacaciones?"
        ),
        "esperado": ["01/10/2026"],
        "nota": "Se espera: 01/10/2026, citando el formato V-01. Esta "
                "prueba usa una conversación nueva, sin historial previo.",
        "nueva_conversacion": True,
    },
]


def ejecutar_pruebas(temperature: float) -> int:
    """Ejecuta las 3 pruebas contra el modelo desplegado.

    Devuelve 0 si las 3 pasan, 1 si alguna falla. La verificación es
    automática por palabras clave y debe confirmarse leyendo la
    respuesta completa (el modelo puede redactar de varias formas).
    """
    project_client, openai_client = crear_clientes()
    modelo = obtener_modelo()
    instrucciones = construir_instrucciones()
    print(f"Ejecutando las 3 pruebas con el modelo: {modelo}\n")
    pasadas = 0
    try:
        for prueba in PRUEBAS:
            print("=" * 70)
            print(prueba["nombre"])
            print(f"Pregunta: {prueba['pregunta']}")
            print(f"Esperado: {prueba['nota']}\n")
            historial = []  # conversación nueva en cada prueba
            try:
                texto = preguntar_modelo(
                    openai_client, modelo, instrucciones, historial,
                    prueba["pregunta"], temperature,
                )
            except Exception as error:  # noqa: BLE001
                print(f"ERROR al consultar el modelo: {error}\n")
                continue
            print(f"Respuesta del asistente:\n{texto}\n")
            texto_min = texto.lower()
            faltantes = [e for e in prueba["esperado"]
                         if e.lower() not in texto_min]
            if not faltantes:
                print("Resultado: PASA ✓")
                pasadas += 1
            else:
                print(f"Resultado: REVISAR — no se encontró: {faltantes}")
    finally:
        project_client.close()
    print("=" * 70)
    print(f"Pruebas pasadas: {pasadas}/3")
    print("Confirma cada resultado leyendo la respuesta completa: el modelo "
          "puede redactar lo correcto con otras palabras.")
    return 0 if pasadas == 3 else 1


# ---------------------------------------------------------------------------
# Entrada principal
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Asistente Operativo Rinosoft (Proyecto Integrador Fase 2).",
    )
    parser.add_argument(
        "--agent", action="store_true",
        help="Chatear con el agente de Foundry en lugar del modelo directo.",
    )
    parser.add_argument(
        "--test", action="store_true",
        help="Ejecutar las 3 pruebas del proyecto contra el modelo desplegado.",
    )
    parser.add_argument(
        "--temperature", type=float, default=0.3,
        help="Temperatura del modelo (0.0 a 2.0). Por defecto 0.3, para "
             "respuestas precisas de validación.",
    )
    args = parser.parse_args()

    if not 0.0 <= args.temperature <= 2.0:
        parser.error("--temperature debe estar entre 0.0 y 2.0.")
    if args.test and args.agent:
        parser.error("--test y --agent no se pueden combinar.")
    if args.test:
        return ejecutar_pruebas(args.temperature)
    if args.agent:
        chat_agente()
        return 0
    chat_modelo(args.temperature)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
