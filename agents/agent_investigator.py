import requests
import json
import redis
import re
import logging
import os
import requests
from datetime import datetime, timezone

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler("../logs/investigator.log"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

REDIS_HOST = "localhost"
REDIS_PORT = 6379
OLLAMA_HOST = "http://localhost:11434"
OLLAMA_MODEL = "llama3"

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

def load_prompt():
    with open("prompts/investigator.txt", "r") as f:
        return f.read()

def analyze_with_llm(event, prompt_template):
    event_text = json.dumps(event, indent=2, ensure_ascii=False)
    full_prompt = prompt_template + "\n" + event_text

    try:
        resp = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={"model": OLLAMA_MODEL, "prompt": full_prompt, "stream": False},
            timeout=120
        )
        resp.raise_for_status()
        raw = resp.json()["response"]
        log.info(f"Respuesta LLM recibida ({len(raw)} chars)")

        # Busca todos los bloques JSON y prueba cada uno
        candidatos = re.findall(r'\{[^{}]*\}', raw, re.DOTALL)
        for candidato in reversed(candidatos):
            try:
                parsed = json.loads(candidato)
                if "ip" in parsed and "severity" in parsed:
                    log.info(f"JSON válido encontrado")
                    return parsed
            except Exception:
                continue

        raise ValueError("No se encontró JSON válido en la respuesta")

    except Exception as e:
        log.error(f"Error llamando al LLM: {e}")
        return None

def save_report(report):
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"../reports/report_{timestamp}.json"
    with open(filename, "w") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    log.info(f"Reporte guardado: {filename}")

def main():
    log.info("Agente Investigador iniciado.")
    log.info(f"PID del proceso: {os.getpid()}")
    prompt = load_prompt()

    log.info("Esperando alertas en Redis...")
    while True:
        item = r.blpop("ainsight:alerts", timeout=30)
        if item is None:
            log.info("Sin alertas nuevas, esperando...")
            continue

        _, payload = item
        event = json.loads(payload)
        log.info(f"[ALERTA RECIBIDA] {event['type']} | IP: {event['src_ip']}")

        log.info("Analizando con LLM...")
        report = analyze_with_llm(event, prompt)

        if report:
            report["severity"] = event.get("severity", report["severity"])  # respetar severidad original
            log.info(f"[REPORTE] {json.dumps(report, ensure_ascii=False)}")
            save_report(report)
        else:
            log.error("No se pudo generar reporte")

if __name__ == "__main__":
    main()