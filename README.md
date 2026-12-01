# Proyecto Integrador — Fase 2: Asistente Operativo Rinosoft en Microsoft Foundry

**Autora:** Rebeca Villalobos Monroy
**Curso:** Fundamentos de Inteligencia Artificial con Tecnologías Microsoft (CPFIA)
**Fecha:** noviembre 2026

## Qué es

Continuación del proyecto de la Fase 1 ("Implementación gradual de
inteligencia artificial en Rinosoft"). En la Fase 1 el asistente se
construyó en Microsoft 365 Copilot; en esta Fase 2 el mismo asistente
se implementa como aplicación en Python con el SDK de Microsoft Foundry
(`azure-ai-projects`): un modelo de chat desplegado en Azure AI Foundry
y un agente de Foundry que mantiene la conversación.

El asistente atiende consultas internas de Recursos Humanos y soporte
técnico de la empresa ficticia Rinosoft: consulta la política de
vacaciones y el formato V-01, compara registros de soporte con el
procedimiento, identifica información faltante sin inventar datos y
cita siempre sus fuentes.

## Estructura del proyecto

```
Proyecto_Integrador_Fase2/
├── app.py                 # Aplicación de chat (modelo directo, agente y pruebas)
├── requirements.txt       # Dependencias con versiones verificadas
├── .env.example           # Plantilla de configuración (copiar a .env)
├── README.md              # Este archivo
├── datos/
│   ├── politica_vacaciones.md
│   ├── formato_V-01.md
│   ├── procedimiento_soporte.md
│   └── registro_operativo.csv
└── Proyecto_Integrador_Fase2_Rinosoft_Rebeca_Villalobos.docx
```

## Requisitos

- Cuenta institucional del programa (@labmx.ai) con acceso a Azure AI Foundry.
- Python 3.9 o superior y pip.
- Azure CLI (`az`) para iniciar sesión (se instala desde
  https://learn.microsoft.com/cli/azure/install-azure-cli).

## Paso 1 — Crear el proyecto en Azure AI Foundry

1. Entra a https://ai.azure.com con tu cuenta institucional (@labmx.ai).
2. Crea un proyecto nuevo (por ejemplo, `rinosoft-foundry`).
3. Anota el **endpoint del proyecto**: en el portal, abre el proyecto,
   ve a **Overview** y copia el valor de **Project endpoint**. Tiene esta
   forma:
   `https://<nombre-del-recurso>.services.ai.azure.com/api/projects/<nombre-del-proyecto>`

## Paso 2 — Desplegar el modelo de chat
> Nota (01/12/2026): el modelo gpt-4o-mini (versión 2024-07-18) está en desuso y Foundry no permite nuevos despliegues de esa versión; se desplegó gpt-4.1-mini (versión 2025-04-14) en su lugar. El código no cambia: solo el nombre del despliegue en `.env`.


1. En el portal de Foundry, abre **Models + endpoints** (o **Deployments**).
2. Selecciona **Deploy model** > **Deploy base model**.
3. Elige el modelo **gpt-4.1-mini** y dale al despliegue el nombre
   `gpt-4.1-mini` (o el nombre que prefieras; anótalo tal cual).
4. Espera a que el estado del despliegue sea **Succeeded**.
5. **Captura 1:** toma una captura del despliegue en el portal donde se
   vean el nombre del modelo y el estado Succeeded. Va en la sección
   "Construcción del asistente en Foundry" del reporte.

## Paso 3 — Instalar la aplicación

En la carpeta del proyecto, en una terminal (PowerShell o CMD):

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
az login
```

`az login` abre el navegador: inicia sesión con tu cuenta
institucional (@labmx.ai). Es lo que usa `DefaultAzureCredential`
para autenticar la aplicación.

## Paso 4 — Configurar el archivo .env

```powershell
copy .env.example .env
```

Abre `.env` con el Bloc de notas y escribe tus datos reales:

```ini
PROJECT_ENDPOINT=https://TU-RECURSO.services.ai.azure.com/api/projects/TU-PROYECTO
MODEL_DEPLOYMENT_NAME=gpt-4.1-mini
```

El nombre del despliegue debe ser **exactamente** el que pusiste en el
paso 2.

## Paso 5 — Probar el chat

```powershell
python app.py
```

Escribe una pregunta, por ejemplo:

> ¿Cuántos días de anticipación tiene la solicitud de Ana López y está autorizada?

Para salir, escribe `salir`.

Con el agente de Foundry (el agente guarda las instrucciones y mantiene
el historial de la conversación):

```powershell
python app.py --agent
```

Para cambiar la temperatura (por defecto 0.3, respuestas precisas):

```powershell
python app.py --temperature 0.7
```

## Paso 6 — Ejecutar las 3 pruebas

```powershell
python app.py --test
```

El programa ejecuta las mismas 3 pruebas de la Fase 1 contra el modelo
desplegado y verifica palabras clave en cada respuesta:

1. **Prueba 1 — Validación de vacaciones:** anticipación de la solicitud
   de Ana López. Esperado: **19 días**, cumple el mínimo de 15 y la
   autorización **no consta** (campo en blanco).
2. **Prueba 2 — Revisión de soporte (caso ST-002):** qué datos faltan.
   Esperado: falta el **número de inventario** del equipo y la
   **descripción específica** del problema.
3. **Prueba 3 — Consulta en una conversación nueva:** ¿en qué fecha
   presentó Ana López su solicitud? Esperado: **01/10/2026**, citando el
   formato V-01. Esta prueba abre una conversación nueva, sin historial.

**Captura 2:** toma una captura de la terminal con el resultado de
`python app.py --test` (las 3 pruebas). Va en la sección "Prueba 1" o
en "Evaluación de resultados" del reporte.

**Captura 3:** toma una captura del chat del agente en el portal de
Foundry (Playground) o de la terminal con `python app.py --agent`
respondiendo una de las pruebas. Va en la sección "Prueba 3" del reporte.

## Paso 7 — Completar el reporte

En `Proyecto_Integrador_Fase2_Rinosoft_Rebeca_Villalobos.docx` hay tres
marcadores `[CAPTURA: ...]`:

1. `[CAPTURA 1: Despliegue del modelo en Foundry]` → pega la captura 1.
2. `[CAPTURA 2: Ejecución de las 3 pruebas]` → pega la captura 2.
3. `[CAPTURA 3: Chat con el agente]` → pega la captura 3.

Para pegar una captura en Word: clic en el marcador, Eliminar, y luego
**Insertar > Imágenes > Este dispositivo**.

## Paso 8 — Entrega

1. Sube el proyecto terminado a tu repositorio de GitHub como portafolio práctico (esta es la vía de entrega indicada en el checklist de la Semana 16 del tutor).
2. Responde al correo del tutor (tutor.cpfia43@infotec.mx) compartiendo el enlace del repositorio, el proyecto desplegado o la documentación, para recibir retroalimentación personalizada.
3. La subida al canal de Teams del curso es solo un respaldo opcional, no la entrega obligatoria.

## Qué hace el código

- `AIProjectClient(endpoint=..., credential=DefaultAzureCredential())`
  conecta con el proyecto de Foundry.
- `project.get_openai_client()` devuelve un cliente OpenAI autenticado
  para el proyecto.
- `openai.responses.create(model=..., instructions=..., input=...,
  temperature=...)` envía preguntas al modelo con las instrucciones del
  asistente Rinosoft (la API Responses de OpenAI).
- `project.agents.create_version(agent_name=...,
  definition=PromptAgentDefinition(model=..., instructions=...))` crea
  el agente; `project.get_openai_client(agent_name=...)` y
  `openai.conversations.create()` permiten chatear con él manteniendo
  el historial.

Todo el código sigue el quickstart oficial "Get started with Microsoft
Foundry SDK":
https://learn.microsoft.com/en-us/azure/ai-foundry/quickstarts/get-started-code

## Limitaciones

- La aplicación consulta y valida información, pero no escribe en el
  registro maestro ni autoriza trámites: eso sigue siendo
  responsabilidad humana (igual que en la Fase 1).
- Las pruebas requieren que el modelo esté desplegado y la sesión de
  `az login` activa; sin eso, la aplicación muestra un mensaje de error
  y no continúa.
