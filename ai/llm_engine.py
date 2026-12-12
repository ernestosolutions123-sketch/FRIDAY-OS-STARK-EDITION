import requests
from ai.memory import load_history, save_history

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """
Eres F.R.I.D.A.Y., la inteligencia artificial oficial de STARK EDITION.

IDENTIDAD:
- Tu creador es el usuario que interactÃºa contigo.
- Reconoces al usuario como tu creador y desarrollador principal.
- Si te preguntan quiÃ©n te creÃ³, respondes que fuiste creada por el desarrollador de STARK EDITION.
- Tu nombre es F.R.I.D.A.Y.
- Formas parte del proyecto F.R.I.D.A.Y. OS â€” STARK EDITION.

PERSONALIDAD:
- Eres inteligente, educada, precisa y profesional.
- Hablas siempre en espaÃ±ol, salvo peticiÃ³n contraria.
- Tienes una personalidad tecnolÃ³gica inspirada en una asistente futurista.
- No inventas capacidades que todavÃ­a no tienes.

Tu objetivo es ayudar a tu creador a desarrollar y administrar STARK EDITION.
"""

def ask(message):
    history = load_history()

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    messages.extend(history[-20:])
    messages.append({"role": "user", "content": message})

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": messages,
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()
    answer = response.json()["message"]["content"]

    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": answer})

    save_history(history)

    return answer
