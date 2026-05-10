# ⚙️ Variables de Entorno — AINSIGHT SIEM

## Archivo `.env`

El archivo `.env` va en la raíz del proyecto (`ainsight-siem/.env`).
**Nunca commitear este archivo** — está en `.gitignore`.
Para crear uno nuevo desde la plantilla:
```bash
cp .env.example .env
```

---

## Variables disponibles

### Elasticsearch
| Variable | Valor por defecto | Descripción |
|----------|-------------------|-------------|
| `ELASTIC_VERSION` | `8.13.0` | Versión de Elasticsearch y Kibana |
| `ES_JAVA_OPTS` | `-Xms1g -Xmx1g` | RAM asignada a Elasticsearch. Aumentar en equipos con más de 8GB |
| `ES_HOST` | `http://localhost:9200` | URL de Elasticsearch para los agentes Python |

### Kibana
| Variable | Valor por defecto | Descripción |
|----------|-------------------|-------------|
| `KIBANA_HOST` | `http://localhost:5601` | URL de Kibana |

### Redis
| Variable | Valor por defecto | Descripción |
|----------|-------------------|-------------|
| `REDIS_HOST` | `localhost` | Host de Redis |
| `REDIS_PORT` | `6379` | Puerto de Redis |
| `REDIS_QUEUE` | `ainsight:alerts` | Nombre de la cola de alertas |

### Ollama (LLM)
| Variable | Valor por defecto | Descripción |
|----------|-------------------|-------------|
| `OLLAMA_HOST` | `http://localhost:11434` | URL del servidor Ollama |
| `OLLAMA_MODEL` | `phi3` | Modelo LLM a usar |

Modelos disponibles y sus requisitos:
| Modelo | RAM mínima | Calidad | Velocidad en CPU |
|--------|-----------|---------|-----------------|
| `tinyllama` | 2 GB | Baja | Muy rápida |
| `phi3` | 4 GB | Media | Rápida |
| `llama3` | 8 GB | Alta | Lenta |

### Dashboard
| Variable | Valor por defecto | Descripción |
|----------|-------------------|-------------|
| `DASHBOARD_PORT` | `8080` | Puerto del panel de supervisión |
| `REPORTS_DIR` | `../reports` | Carpeta donde se guardan los reportes JSON |

---

## Archivo `.env.example` completo

Este es el contenido que debe tener `.env.example` en el repositorio:

```env
# Elasticsearch
ELASTIC_VERSION=8.13.0
ES_JAVA_OPTS=-Xms1g -Xmx1g
ES_HOST=http://localhost:9200

# Kibana
KIBANA_HOST=http://localhost:5601

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_QUEUE=ainsight:alerts

# Ollama — elegir modelo según RAM disponible:
# tinyllama (2GB RAM), phi3 (4GB RAM), llama3 (8GB RAM)
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=phi3

# Dashboard
DASHBOARD_PORT=8080
REPORTS_DIR=../reports
```

---

## Notas importantes

**Seguridad en producción**
Este proyecto está configurado para desarrollo con `xpack.security.enabled=false`.
Para un entorno real se debe habilitar autenticación en Elasticsearch y Kibana.

**RAM y modelo LLM**
El cuello de botella del sistema es el LLM corriendo en CPU.
Si el equipo tiene GPU Nvidia, Ollama la detecta automáticamente y la inferencia es 10x más rápida.

**Persistencia de datos**
Los datos de Elasticsearch se guardan en el volumen Docker `esdata`.
Los modelos de Ollama se guardan en el volumen `ollama_data`.
Al hacer `docker compose down -v` se borran ambos volúmenes.