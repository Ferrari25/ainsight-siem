import time
import json
import yaml
import redis
import logging
from datetime import datetime, timezone, timedelta
import os
# pyrefly: ignore [missing-import]
from elasticsearch import Elasticsearch

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler("../app/logs/detector.log"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

ES_HOST = os.getenv("ES_HOST", "http://localhost:9200")
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", 30))

es = Elasticsearch(ES_HOST)
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

def already_alerted(ip):
    """Retorna True si ya alertamos esta IP en los últimos 5 minutos."""
    key = f"ainsight:alerted:{ip}"
    return r.exists(key)

def mark_alerted(ip):
    """Marca la IP como alertada por 5 minutos."""
    key = f"ainsight:alerted:{ip}"
    r.setex(key, 300, "1")  # 300 segundos = 5 minutos


def publish_alert(event):
    """Publica el evento en Redis para el Agente 2."""
    payload = json.dumps(event)
    r.rpush("ainsight:alerts", payload)
    log.info(f"[ALERTA PUBLICADA] {event['type']} | IP: {event['src_ip']} | Intentos: {event['attempts']}")

def check_ssh_bruteforce():
    """Detecta IPs con mas de 5 intentos fallidos SSH en los ultimos 60 segundos."""
    now = datetime.now(timezone.utc)
    since = (now - timedelta(seconds=60)).isoformat()

    query = {
        "size": 0,
        "query": {
            "bool": {
                "must": [
                    {"range": {"@timestamp": {"gte": since}}},
                    {"bool": {"should": [
                        {"match_phrase": {"message": "Failed password"}},
                        {"match_phrase": {"message": "Invalid user"}}
                    ]}}
                ]
            }
        },
        "aggs": {
            "by_ip": {
                "terms": {"field": "host.name.keyword", "size": 100},
                "aggs": {
                    "attempts": {"value_count": {"field": "@timestamp"}}
                }
            }
        }
    }

    try:
        resp = es.search(index="syslog-auth-*", body=query)
        buckets = resp["aggregations"]["by_ip"]["buckets"]
        for bucket in buckets:
            ip = bucket["key"]
            count = bucket["attempts"]["value"]
            if count >= 5:
                if already_alerted(ip):
                    log.info(f"[SKIP] IP {ip} ya alertada recientemente")
                else:
                    event = {
                        "type": "ssh_bruteforce",
                        "src_ip": ip,
                        "attempts": count,
                        "severity": "CRITICAL" if count >= 10 else "HIGH" if count >= 5 else "MEDIUM" if count >= 3 else "LOW",
                        "timestamp": now.isoformat(),
                        "message": f"SSH brute force detectado: {count} intentos desde {ip}"
                    }
                    publish_alert(event)
                    mark_alerted(ip)
            else:
                log.info(f"IP {ip}: {count} intentos (umbral no alcanzado)")
    except Exception as e:
        log.error(f"Error consultando Elasticsearch: {e}")

def main():
    log.info("Agente Detector iniciado. Monitoreando cada 30 segundos...")
    log.info(f"PID del proceso: {os.getpid()}")
    while True:
        log.info("Consultando Elasticsearch...")
        check_ssh_bruteforce()
        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    main()
    