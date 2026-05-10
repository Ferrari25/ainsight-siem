# 🚀 Guía de Instalación — AINSIGHT SIEM

## Requisitos Previos

### Hardware mínimo
| Recurso | Mínimo | Recomendado |
|---------|--------|-------------|
| RAM | 8 GB | 16 GB |
| CPU | 4 núcleos | 6+ núcleos |
| Disco | 20 GB libres | 40 GB SSD |

### Software requerido
```bash
docker --version        # 24.0+
docker compose version  # 2.0+
python3 --version       # 3.10+
git --version           # 2.0+
```

> Sistema operativo recomendado: **Parrot OS** o cualquier distribución Debian/Ubuntu.

---

## Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/Ferrari25/ainsight-siem.git
cd ainsight-siem
```

### 2. Configurar variables de entorno
```bash
cp .env.example .env
# Editar .env con tu configuración (ver docs/variables-entorno.md)
```

### 3. Ajuste del sistema para Elasticsearch
```bash
sudo sysctl -w vm.max_map_count=262144
echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
```

### 4. Levantar el stack de infraestructura
```bash
docker compose up -d
```

Verificar que todos los servicios estén corriendo:
```bash
docker compose ps
```

Esperá ~60 segundos y verificá:
| Servicio | URL |
|----------|-----|
| Kibana | http://localhost:5601 |
| Elasticsearch | http://localhost:9200 |
| Dashboard Supervisor | http://localhost:8080 |

### 5. Descargar el modelo LLM
```bash
docker exec -it ainsight-ollama ollama pull phi3
```
> ⚠️ phi3 pesa ~2GB. Requiere ~4GB de RAM libre para correr.
> Si tenés 8GB+ de RAM podés usar `llama3` (~4.7GB) para mejor calidad.

---

## Ejecutar los Agentes

Los agentes corren fuera de Docker como procesos Python.
Necesitás **3 terminales abiertas** simultáneamente.

### Preparar el entorno virtual (solo la primera vez)
```bash
cd agents
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Terminal 1 — Agente Detector
```bash
cd ~/ainsight-siem/agents
source venv/bin/activate
python agent_detector.py
```
Salida esperada:

[INFO] Agente Detector iniciado. Monitoreando cada 30 segundos...
[INFO] PID del proceso: 12345
[INFO] Consultando Elasticsearch...
[INFO] POST http://localhost:9200/syslog-auth-*/_search [status:200]

### Terminal 2 — Agente Investigador
```bash
cd ~/ainsight-siem/agents
source venv/bin/activate
python agent_investigator.py
```
Salida esperada:

[INFO] Agente Investigador iniciado.
[INFO] PID del proceso: 12346
[INFO] Esperando alertas en Redis...

### Terminal 3 — Dashboard
```bash
cd ~/ainsight-siem/dashboard
source ../agents/venv/bin/activate
python app.py
```
Salida esperada:

Running on http://0.0.0.0:8080

