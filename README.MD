# GM AI Agents — GM-COMPONENTS

## Requisitos previos

Antes de instalar, asegúrate de tener:

- **Node.js LTS** → https://nodejs.org/
- **Python 3.11** (con el launcher `py`) → https://www.python.org/downloads/release/python-3110/
- Una clave de API de **Groq** → https://console.groq.com/
- Una clave de API de **Voyage** → https://www.voyageai.com/
- (Opcional) Un URI de **MongoDB** si vas a usar persistencia de memoria

## Instalación (primera vez)

1. Clona o descarga este repositorio.
2. Ejecuta `instalar-dependencias.bat`. Esto instala todas las dependencias (Node.js + Python) y crea un archivo `.env` en la raíz.
3. Abre el archivo `.env` recién creado y completa tus claves:
   GROQ_API_KEY=tu_clave_groq

VOYAGE_API_KEY=tu_clave_voyage

MONGODB_URI=tu_uri_mongodb (opcional)

4. Ejecuta `preparar-env.bat`. Esto distribuye tus claves a `backend/.env`, `groq-proxy/.env` y `agentes/.env`.
5. Ejecuta `levantar_todo.bat`. Esto levanta todos los servicios automáticamente.

## Uso

Una vez levantado todo, abre en tu navegador:

- **App principal:** http://localhost:4200/ia-hub
- **Dashboard de observabilidad EV3:** http://localhost:8501

Dentro de la app, prueba: `IA Hub → Agentes EV2 → Observabilidad EV3`.

## Puertos utilizados

| Servicio                     | Puerto |
| ---------------------------- | ------ |
| Frontend Angular/Ionic       | 4200   |
| Backend de recomendaciones   | 4000   |
| Groq Proxy                   | 8787   |
| Servicio de agentes (Python) | 8011   |
| Dashboard Streamlit EV3      | 8501   |

Asegúrate de que estos puertos estén libres antes de ejecutar `levantar_todo.bat`.

## Problemas comunes

- **"Node.js no esta instalado"** → instala Node.js LTS y vuelve a correr `instalar-dependencias.bat`.
- **"Python 3.11 no encontrado"** → instala Python 3.11 marcando la opción "Add to PATH" durante la instalación, y asegúrate de tener el launcher `py` disponible.
- **Las respuestas de la IA fallan** → revisa que tus claves `GROQ_API_KEY` y `VOYAGE_API_KEY` en `.env` sean válidas, y que hayas corrido `preparar-env.bat` después de completarlas.
- **El dashboard Streamlit no abre** → revisa que el puerto 8501 esté libre y que no haya otro proceso usándolo.
