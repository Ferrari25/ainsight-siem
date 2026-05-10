bashcat > docs/agentes.md << 'EOF'
# 🤖 Documentación de Agentes — AINSIGHT SIEM

## Visión General

El sistema tiene 2 agentes Python que corren de forma independiente y se comunican a través de Redis.
Elasticsearch → [Agente 1: Detector] → Redis → [Agente 2: Investigador] → reports/ → Dashboard

---

## Agente 1 — Detector (`agents/agent_detector.py`)

### ¿Qué hace?
Consulta Elasticsearch cada 30 segundos buscando patrones de ataque usando reglas Sigma.
Si detecta un patrón sospechoso, publica una alerta en Redis para que el Agente 2 la procese.
No usa LLM — es lógica determinista, auditable y sin costo de inferencia.

### Entrada
- **Fuente:** Elasticsearch, índice `syslog-auth-*`
- **Campos que analiza:**
  - `message` — busca `"Failed password"` o `"Invalid user"`
  - `@timestamp` — ventana de tiempo de 60 segundos
  - `host.name.keyword` — agrupa intentos por IP

### Salida
Publica en Redis (cola `ainsight:alerts`) un JSON con este formato:
```json
{
  "type": "ssh_bruteforce",
  "src_ip": "192.168.1.100",
  "attempts": 6,
  "severity": "HIGH",
  "timestamp": "2026-05-10T19:00:00+00:00",
  "message": "SSH brute force detectado: 6 intentos desde 192.168.1.100"
}
```

### Reglas de detección
| Regla | Archivo | Umbral | Ventana |
|-------|---------|--------|---------|
| SSH Brute Force | `sigma_rules/ssh_bruteforce.yml` | 5 intentos | 60 segundos |
| Port Scan | `sigma_rules/port_scan.yml` | — | — |

### Lógica de severidad
| Intentos | Severidad |
|----------|-----------|
| 1–2 | LOW |
| 3–4 | MEDIUM |
| 5–9 | HIGH |
| 10+ | CRITICAL |

### Variables configurables
```python
POLL_INTERVAL = 30      # segundos entre consultas
THRESHOLD = 5           # intentos para disparar alerta
TIME_WINDOW = 60        # ventana de tiempo en segundos
```

### Cómo ejecutar
```bash
cd agents
source venv/bin/activate
python agent_detector.py
```

### Salida esperada en consola/log
[INFO] Agente Detector iniciado. Monitoreando cada 30 segundos...<br>
[INFO] PID del proceso: 12345<br>
[INFO] Consultando Elasticsearch...<br>
[INFO] POST http://localhost:9200/syslog-auth-*/_search [status:200]<br>
[INFO] [ALERTA PUBLICADA] ssh_bruteforce | IP: 192.168.1.100 | Intentos: 6<br>

### Log
logs/detector.log

---

## Agente 2 — Investigador (`agents/agent_investigator.py`)

### ¿Qué hace?
Escucha la cola Redis esperando alertas del Agente 1.
Cuando recibe una, llama al LLM local (Ollama) para generar un análisis en lenguaje natural
y guarda el reporte en `reports/` para que el Dashboard lo muestre.

### Entrada
- **Fuente:** Redis, cola `ainsight:alerts` (bloqueante, espera hasta que llegue algo)
- **Formato:** JSON publicado por el Agente 1 (ver arriba)

### Salida
Archivo JSON guardado en `reports/report_YYYYMMDD_HHMMSS.json`:
```json
{
  "ip": "192.168.1.100",
  "attack_type": "ssh_bruteforce",
  "severity": "HIGH",
  "confidence": 0.90,
  "explanation": "Se detectaron 6 intentos fallidos de autenticación SSH en 60 segundos. El patrón es consistente con un ataque de fuerza bruta automatizado.",
  "recommended_action": "Bloquear la IP en el firewall y revisar los logs de acceso.",
  "requires_approval": true
}
```

### Prompt
El prompt que guía al LLM está en `agents/prompts/investigator.txt`.
Modificarlo cambia el tono y detalle de los reportes sin tocar código.

### Modelo LLM
| Variable | Valor por defecto | Alternativa |
|----------|-------------------|-------------|
| `OLLAMA_MODEL` | `phi3` (2GB RAM) | `llama3` (6GB RAM) |

### Variables configurables
```python
OLLAMA_MODEL = "phi3"               # modelo a usar
OLLAMA_HOST = "http://localhost:11434"
REDIS_HOST = "localhost"
```

### Cómo ejecutar
```bash
cd agents
source venv/bin/activate
python agent_investigator.py
```

### Salida esperada en consola/log
[INFO] Agente Investigador iniciado.
[INFO] PID del proceso: 12346
[INFO] Esperando alertas en Redis...
[INFO] [ALERTA RECIBIDA] ssh_bruteforce | IP: 192.168.1.100
[INFO] Analizando con LLM...
[INFO] Respuesta LLM recibida (800 chars)
[INFO] JSON válido encontrado
[INFO] [REPORTE] {"ip": "192.168.1.100", ...}
[INFO] Reporte guardado: ../reports/report_20260510_190000.json

### Log
logs/investigator.log

---

## Comunicación entre Agentes

Los agentes están desacoplados — si el Agente 2 cae, las alertas quedan en Redis
y se procesan cuando vuelve a levantarse. No se pierde ninguna alerta.
Redis cola: ainsight:alerts

Agente 1 escribe con RPUSH (agrega al final)
Agente 2 lee con BLPOP  (consume del frente, bloqueante)


---

## Archivos de Reglas Sigma
agents/sigma_rules/
├── ssh_bruteforce.yml    # detecta fuerza bruta SSH
└── port_scan.yml         # detecta escaneo de puertos (Nmap)

Estas reglas definen los patrones de detección del Agente 1.
Agregar una nueva regla = agregar un nuevo archivo YAML + una función en `agent_detector.py`.
EOF
Verificá:
bashcat docs/agentes.md | head -20