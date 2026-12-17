# Clase 01 · Async + clientes de LLM (OpenAI, Anthropic y Mock)

Código hecho en vivo en la primera clase de **AI Engineering**.
Armamos una mini app que le hace la misma pregunta a un LLM y puede cambiar de proveedor (OpenAI, Anthropic o un cliente falso) **sin tocar el código**, solo cambiando una variable del `.env`.

> Esta es la base de la **Pre-entrega 1**.

---

## 🚀 Cómo levantar el proyecto

### 1. Requisitos

- **Python 3.12 o superior** → `python --version`
- **VS Code** con la extensión *Python*
- (Opcional) API key de **OpenAI** y/o **Anthropic**. Sin keys también funciona con el proveedor `mock`.

### 2. Crear y activar el entorno virtual

Un entorno virtual (`.venv`) es como el `node_modules` de Node: las librerías quedan dentro del proyecto y no en toda la PC.

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> Si PowerShell no te deja activarlo:
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` y volvé a activar.

**Mac / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Vas a ver `(.venv)` al principio de la terminal: eso significa que está activo.

### 3. Instalar las dependencias

```bash
pip install -r requirements.txt
```

| Librería | Para qué sirve | En Node sería… |
|---|---|---|
| `openai` | SDK oficial para hablar con los modelos de OpenAI (ChatGPT) | `openai` |
| `anthropic` | SDK oficial para hablar con los modelos de Anthropic (Claude) | `@anthropic-ai/sdk` |
| `pydantic` | Valida y tipa los datos | `zod` |
| `pydantic-settings` | Lee las variables del `.env` | `dotenv` + `zod` |
| `httpx` | Pedidos HTTP async (lo usamos con PokeAPI) | `fetch` / `axios` |

### 4. Crear el archivo `.env`

Copiá el ejemplo y completalo:

```powershell
copy .env.example .env      # Windows
cp .env.example .env        # Mac / Linux
```

```env
# Proveedor activo: openai | anthropic | mock (mock no necesita key)
LLM_PROVIDER=mock
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-6-luna
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-haiku-5-5
```

⚠️ El `.env` tiene que estar **en la misma carpeta desde donde corrés `python`** (junto a `main.py`). Si no lo encuentra, el programa usa `mock` por defecto sin avisar.

🔒 El `.env` **nunca se sube a GitHub** (ya está en el `.gitignore`). Solo se sube `.env.example`, sin keys reales.

### 5. Correr

```bash
# La app: pregunta "¿Qué es la entropía?" en modo normal y en streaming
python main.py

# Las demos de la primera parte de la clase
python demo-clase/01_sync_vs_async.py
python demo-clase/02_gather_timeout.py
```

Para cambiar de proveedor: editá `LLM_PROVIDER` en el `.env` (`mock` → `openai` → `anthropic`) y volvé a correr `python main.py`. **El código no cambia.**

---

## 📁 Estructura

```
CLASE_01/
├── demo-clase/
│   ├── 01_sync_vs_async.py   # mismo trabajo síncrono vs asíncrono + bonus PokeAPI (pikachu)
│   └── 02_gather_timeout.py  # gather, timeout y manejo de errores
├── schemas.py            # Modelos de datos con Pydantic (ChatMessage, GenerationParams, ModelResponse)
├── config.py             # Lee el .env (pydantic-settings). Las keys como SecretStr
├── base.py               # "Interface" común: generate() y stream()
├── cliente_mock.py       # Cliente FALSO: gratis, sin internet, sin key
├── cliente_openai.py     # Cliente real de OpenAI (AsyncOpenAI)
├── cliente_anthropic.py  # Cliente real de Anthropic (AsyncAnthropic)
├── fabrica.py            # Elige el cliente según LLM_PROVIDER + reintentos ante errores
├── main.py               # Punto de entrada
├── requirements.txt
├── .env.example
└── .gitignore
```

### Cómo se conectan

```
main.py ──► fabrica.crear_cliente() ──► lee LLM_PROVIDER del .env (config.py)
                     │
         ┌───────────┼─────────────┐
         ▼           ▼             ▼
   OpenAIClient  AnthropicClient  MockClient     ← los 3 cumplen BaseLLMClient (base.py)
         │           │             │
         └───────────┴─────────────┘
                     ▼
     generate()  →  ModelResponse (schemas.py)
     stream()    →  pedacitos de texto, uno por uno
```

`main.py` no sabe qué proveedor usa: solo sabe que el cliente tiene `generate()` y `stream()`.

---

## 📚 Lo que vimos en la clase

### 1. Programación asíncrona (asyncio)

- **Síncrono:** cada tarea espera a que termine la anterior. 3 llamadas de 2 s = **6 s**.
- **Asíncrono:** mientras una tarea espera (red, LLM, API), el programa avanza con otra. 3 llamadas de 2 s = **~2 s**.
- Analogía del **restaurante**: un mozo no se queda parado al lado de la cocina esperando un plato, toma otros pedidos mientras tanto.
- Llamar a un LLM es **esperar a la red**, por eso todo el curso usa async.

### 2. De TypeScript a Python (async)

| TypeScript / JavaScript | Python |
|---|---|
| `async function f() {}` | `async def f():` |
| `await promesa` | `await corrutina` |
| `Promise` | corrutina (lo que devuelve una `async def` sin await) |
| `Promise.all([...])` | `await asyncio.gather(...)` |
| `setTimeout` / `AbortController` | `async with asyncio.timeout(30):` |
| el event loop arranca solo | `asyncio.run(main())` |
| `try / catch` | `try / except` |
| `for await (const x of stream)` | `async for x in stream:` |
| `function*` + `yield` | `async def` + `yield` (async generator) |

> **Corrutina:** una función `async def` que todavía no se ejecutó. Recién corre cuando le hacés `await` (o la pasás a `gather`). En JS, la Promise arranca apenas la creás; en Python, no.

### 3. Consumir una API externa (PokeAPI)

En `01_sync_vs_async.py` hay un bonus con `httpx.AsyncClient`: buscamos a **pikachu** en `https://pokeapi.co` (API pública, sin key) y mostramos su tipo y su peso. Después buscamos varios pokémon a la vez con `gather`.

### 4. De TypeScript a Python (el proyecto)

| Concepto | TypeScript | Python |
|---|---|---|
| Validar datos | `zod` | `pydantic` (`BaseModel`) |
| Variables de entorno | `dotenv` | `pydantic-settings` (`BaseSettings`) |
| Ocultar secretos | — | `SecretStr` (al imprimir muestra `**********`) |
| Interface | `interface LLMClient {}` | `class BaseLLMClient(ABC)` + `@abstractmethod` |
| Implementar interface | `class X implements LLMClient` | `class X(BaseLLMClient)` |
| Importar | `import { x } from "./archivo"` | `from archivo import x` |

### 5. SDK y los dos proveedores

Un **SDK** es la librería oficial que te da cada empresa para usar su API sin armar los pedidos HTTP a mano.

- **OpenAI** es la empresa que hace ChatGPT.
- **Anthropic** es la empresa que hace Claude.

| | OpenAI | Anthropic |
|---|---|---|
| Cliente | `AsyncOpenAI()` | `AsyncAnthropic()` |
| Pedir respuesta | `client.chat.completions.create(...)` | `client.messages.create(...)` |
| Leer el texto | `resp.choices[0].message.content` | `resp.content[0].text` |
| Prompt de sistema | va dentro de `messages` | parámetro aparte: `system=...` |
| Máximo de tokens | `max_completion_tokens` (opcional) | `max_tokens` (**obligatorio**) |
| Streaming | `stream=True` | `client.messages.stream(...)` |

### 6. Patrón Factory y cliente Mock

- **Factory** (`fabrica.py`): una función decide qué objeto crear (`crear_cliente()` mira `LLM_PROVIDER`). El resto del código no se entera.
- **Mock** (`cliente_mock.py`): un cliente **falso que hicimos nosotros** (no viene en los SDK). Devuelve siempre la misma respuesta. Sirve para programar y probar gratis, sin internet y sin keys.
- `fabrica.py` tuvo **dos versiones**: la v1 solo devolvía el mock; la v2 elige el proveedor, valida la key y agrega reintentos.

### 7. Resiliencia: errores y reintentos

`generar_con_reintentos()` en `fabrica.py`:

- **Timeout** de 30 s con `asyncio.timeout(30)`.
- **Errores temporales** (429 *rate limit*, problemas de red, timeout): espera y reintenta, cada vez el doble (2 s, 4 s…). Esto se llama **backoff exponencial**.
- **Errores que no se arreglan reintentando** (por ejemplo una API key inválida → `AuthenticationError`): avisa con un mensaje y **no rompe el programa**.

### 8. Streaming

En vez de esperar la respuesta completa, la mostramos **pedacito por pedacito** apenas llega (como escribe ChatGPT):

```python
async for pedazo in cliente.stream(mensajes, params):
    print(pedazo, end="", flush=True)
```

---

## 🧯 Errores comunes

| Problema | Causa | Solución |
|---|---|---|
| `python` no se reconoce | Python no está en el PATH | Reinstalá Python tildando *Add to PATH* |
| `No module named 'openai'` | El `.venv` no está activo o faltó instalar | Activá el `.venv` y corré `pip install -r requirements.txt` |
| Responde `[mock]` aunque pusiste `anthropic` | No encuentra el `.env` | El `.env` tiene que estar junto a `main.py` y correr desde esa carpeta |
| `Falta ANTHROPIC_API_KEY en el .env` | La variable está vacía o mal escrita | Revisá el nombre exacto en el `.env` |
| `AuthenticationError` (401) | Key inválida, vencida o cortada | Generá una nueva key en la consola del proveedor |
| `RateLimitError` (429) / sin crédito | Demasiados pedidos o cuenta sin saldo | Esperá, o cargá crédito en la cuenta |

---

## 🔒 Seguridad de las API keys

- Las keys van **solo** en el `.env`. Nunca en el código, nunca en capturas, nunca en GitHub.
- Si una key se filtró: **revocala** en la consola del proveedor y generá otra.
- Paso a paso para sacar las keys: ver el PDF **Guía API Keys Claude / OpenAI** que compartimos en la clase.
