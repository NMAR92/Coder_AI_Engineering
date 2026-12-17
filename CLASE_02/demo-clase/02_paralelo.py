import asyncio

from langchain_core.language_models import FakeListChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel

# Modelos falsos: uno por tarea, para que cada uno responda algo distinto.
# Con un modelo real (ChatOpenAI o ChatAnthropic) alcanza con UNO solo para las tres tareas.
modelo_sentimiento = FakeListChatModel(responses=["negativo"] * 2)
modelo_tema = FakeListChatModel(responses=["demora en soporte"] * 2)
modelo_ticket = FakeListChatModel(
    responses=["URGENTE: cliente espera respuesta a su reclamo hace 3 días."]
)
parser = StrOutputParser()


# Tarea A: ¿la reseña es positiva, negativa o neutra?
sentimiento = (
    ChatPromptTemplate.from_template(
        "¿Es positiva, negativa o neutra? Una palabra: {resena}"
    )
    | modelo_sentimiento
    | parser
)

# Tarea B: ¿de qué se queja?
tema = (
    ChatPromptTemplate.from_template("¿De qué se queja? Máximo 3 palabras: {resena}")
    | modelo_tema
    | parser
)

# PASO 1: las dos tareas A LA VEZ (como asyncio.gather de la clase 01).
# Devuelve un diccionario con un nombre por tarea: {"sentimiento": "...", "tema": "..."}
analisis = RunnableParallel(sentimiento=sentimiento, tema=tema)


# PASO 2: el ticket usa los dos resultados.
# Los huecos {sentimiento} y {tema} se llaman IGUAL que las claves del diccionario del paso 1.
ticket = (
    ChatPromptTemplate.from_template(
        "Sentimiento: {sentimiento}. Tema: {tema}. Escribí un ticket de una línea."
    )
    | modelo_ticket
    | parser
)

# La cadena completa: paso 1 → paso 2
cadena = analisis | ticket


async def main():
    resena = "Hace 3 días que espero que respondan mi reclamo y nadie me contesta."
    print("Reseña:", resena, "\n")

    print("Paso 1 · las dos tareas a la vez:")
    print("  ", await analisis.ainvoke({"resena": resena}), "\n")

    print("Paso 1 + paso 2 · el ticket final:")
    print("  ", await cadena.ainvoke({"resena": resena}))


if __name__ == "__main__":
    asyncio.run(main())
