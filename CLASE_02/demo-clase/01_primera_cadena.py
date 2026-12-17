import asyncio
import os  # 🆕 CAMBIO: para leer ANTHROPIC_MODEL del .env

from dotenv import load_dotenv  # 🆕 CAMBIO: carga el .env (como dotenv en Node)
from langchain_anthropic import ChatAnthropic  # 🆕 CAMBIO: modelo real de Anthropic

# from langchain_core.language_models import FakeListChatModel  # ⏸️ INACTIVO: modelo falso
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

# 🆕 CAMBIO: busca el .env desde esta carpeta hacia arriba (encuentra el de CLASE_02)
load_dotenv()


# 1) PROMPT: un mensaje con un hueco {tema} (como un template literal de JS: `Explicá ${tema}`)
prompt = ChatPromptTemplate.from_template(
    "Explicá {tema} en una oración, para un chico de 10 años."
)

# ⏸️ INACTIVO (antes): para volver al mock, descomentá este bloque y su import, y comentá ChatAnthropic
# # 2) MODELO: falso, gratis y sin key. Siempre responde lo mismo (como el mock de la clase 01)
# modelo = FakeListChatModel(
#     responses=[
#         "La entropía es cuánto desorden hay: tu cuarto siempre tiende a desordenarse."
#     ]
#     * 2
# )

# 2) MODELO: 🆕 CAMBIO: ahora es Claude de verdad (necesita internet y key, y cada llamada se cobra)
# La key no se escribe acá: ChatAnthropic lee sola ANTHROPIC_API_KEY del entorno
modelo = ChatAnthropic(
    model=os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"),
    max_tokens=1024,  # tope de tokens de la respuesta
)

# 3) PARSER: de la respuesta del modelo se queda solo con el texto
parser = StrOutputParser()


async def main():
    entrada = {"tema": "la entropía"}

    # ----- Pieza por pieza: así vemos qué sale de cada una -----
    mensaje = await prompt.ainvoke(entrada)
    print("1) El PROMPT arma el mensaje:")
    print("  ", mensaje.to_string(), "\n")

    respuesta = await modelo.ainvoke(mensaje)
    print("2) El MODELO responde con un objeto (AIMessage), no con un texto:")
    print("  ", repr(respuesta)[:90], "...\n")

    texto = await parser.ainvoke(respuesta)
    print("3) El PARSER saca solo el texto:")
    print("  ", texto, "\n")

    # ----- Lo mismo, en una sola línea: la CADENA -----
    # El | es la cinta transportadora: lo que sale de una pieza entra en la siguiente
    cadena = prompt | modelo | parser
    print("Todo junto con la cadena (prompt | modelo | parser):")
    print("  ", await cadena.ainvoke(entrada))


if __name__ == "__main__":
    asyncio.run(main())
