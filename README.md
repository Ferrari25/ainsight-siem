# 🛡️ AINSIGHT SIEM
### Orquestación Agéntica de Ciberseguridad

> Sistema de Detección y Análisis Asistido por Inteligencia Artificial para Ataques de Reconocimiento de Red y Fuerza Bruta SSH, construido sobre Elastic SIEM con una capa propietaria de Agentes de IA.

**Proyecto Final — Analista de Sistemas de Información · 2025**

---

## 📋 Tabla de Contenidos

- [Descripción del Proyecto](#-descripción-del-proyecto)
- [Arquitectura](#-arquitectura)
- [Vectores de Ataque Detectados](#-vectores-de-ataque-detectados)
- [Stack Tecnológico](#-stack-tecnológico)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Requisitos Previos](#-requisitos-previos)
- [Instalación y Ejecución](#-instalación-y-ejecución)
- [Agentes de IA](#-agentes-de-ia)
- [Dashboard de Supervisión](#-dashboard-de-supervisión)
- [Marco Legal](#-marco-legal)
- [Hoja de Ruta](#-hoja-de-ruta)
- [Equipo](#-equipo)

---

## 📌 Descripción del Proyecto

AINSIGHT SIEM es un **sistema de gestión de eventos e información de seguridad cognitivo** que combina la potencia probada de **Elastic SIEM** con una capa propietaria de **Agentes de Inteligencia Artificial** capaces de razonar sobre eventos, investigar contexto histórico y recomendar contramedidas de forma autónoma.

El sistema no solo detecta amenazas — las **comprende, investiga y propone respuestas** en lenguaje natural, siempre bajo la supervisión y aprobación de un operador humano.

### El problema que resuelve

Las organizaciones modernas generan millones de eventos de seguridad diarios. El cuello de botella no es la falta de datos, sino la **incapacidad humana de procesarlos a la velocidad del ataque**:

- Alertas masivas sin contexto ni priorización
- Respuesta manual demasiado lenta frente a amenazas automatizadas
- Alta carga cognitiva extrínseca sobre los equipos de seguridad
- Fatiga de alertas que lleva a pasar por alto eventos críticos

AINSIGHT cierra esta brecha con un pipeline automatizado de detección, análisis e investigación.

---

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                    RED UNIVERSITARIA (Lab)                   │
│              VM Atacante  ←→  VM Víctima                     │
└──────────────────────────┬──────────────────────────────────┘
                           │
              ┌────────────▼────────────┐
              │   CAPA 1 · INGESTA      │
              │  Suricata (IDS/Nmap)    │
              │  Auditd  (SSH BruteF.)  │
              │  Filebeat / Logstash    │
              └────────────┬────────────┘
                           │
              ┌────────────▼────────────┐
              │   Elasticsearch         │
              │   Índices de alertas    │
              └────────────┬────────────┘
                           │
         ┌─────────────────┴──────────────────┐
         │                                    │
┌────────▼────────┐                 ┌─────────▼────────┐
│  AGENTE 1       │                 │  AGENTE 2        │
│  Detector       │──── Redis ─────▶│  Investigador    │
│  (Sigma Rules)  │     Queue       │  (LLM / Ollama)  │
└─────────────────┘                 └─────────┬────────┘
                                              │
                              ┌───────────────▼──────────────┐
                              │   CAPA 3 · SUPERVISIÓN        │
                              │   Kibana Dashboard            │
                              │   Panel aprobación humana     │
                              └──────────────────────────────┘
```

### Principios de Diseño

- **Ley de Conway aplicada**: 2 agentes con responsabilidades claras = 2 módulos desacoplados = 2 equipos de desarrollo sin fricción.
- **Supervisión humana obligatoria**: ninguna acción sobre la red se ejecuta sin aprobación explícita del operador (cumplimiento Ley 25.326).
- **Carga cognitiva reducida**: el LLM genera explicaciones en lenguaje natural, eliminando la necesidad de que el operador interprete logs crudos.

---

## 🎯 Vectores de Ataque Detectados

### Ataque 1 — Reconocimiento de Red (Nmap)

| Campo | Detalle |
|---|---|
| **Fuente de datos** | Suricata IDS + Zeek |
| **Índice ES** | `suricata.alerts-*`, `zeek-conn-*` |
| **Patrón detectado** | Múltiples conexiones a puertos distintos desde 1 IP en ventana de tiempo |
| **Regla Sigma** | `Port Scan Detection` |
| **Campo clave** | `alert.signature`, `src_ip`, `id.orig_h` |
| **Respuesta del sistema** | Alerta + reporte LLM + opción de bloqueo de IP |

### Ataque 2 — Fuerza Bruta SSH

| Campo | Detalle |
|---|---|
| **Fuente de datos** | Auditd / Syslog via Filebeat |
| **Índice ES** | `syslog-auth-*` |
| **Patrón detectado** | N intentos de autenticación fallida contra el mismo usuario en < T segundos |
| **Regla Sigma** | `SSH Brute Force Detection` |
| **Campo clave** | `message LIKE 'Failed password'`, `src_ip` |
| **Respuesta del sistema** | Alerta + reporte LLM + bloqueo IP via `iptables` (con aprobación) |

---

## 🛠️ Stack Tecnológico

| Capa | Tecnología | Justificación |
|---|---|---|
| **Detección** | Suricata + Zeek | IDS open-source estándar industrial. Alertas en JSON compatibles con ELK. |
| **Recolección** | Filebeat / Elastic Agent | Agente liviano de Elastic para envío de logs a Logstash. |
| **Procesamiento** | Logstash + Elasticsearch 8.x | Pipeline de normalización + motor de indexación a escala. |
| **Visualización** | Kibana 8.x | Dashboard de supervisión con panel de aprobación humana. |
| **Agente 1** | Python + `elasticsearch-py` + Sigma Rules | Detección determinista, auditable, sin costo de inferencia LLM. |
| **Agente 2** | Python + Ollama (LLM local) | Razonamiento en lenguaje natural. Privacidad: modelo 100% local. |
| **Cola de mensajes** | Redis | Desacoplamiento entre agentes. Resiliencia ante fallos. |
| **Infraestructura** | Docker + Docker Compose | Cada servicio en contenedor aislado. Reproducible en un solo comando. |

---

## 📁 Estructura del Proyecto

```
ainsight-siem/
│
├── 📄 docker-compose.yml          # Orquestación de todos los servicios
├── 📄 .env                        # Variables de entorno (no commitear)
├── 📄 .env.example                # Plantilla de variables de entorno
├── 📄 Makefile                    # Comandos shortcuts (make up, make down, etc.)
│
├── 📁 elastic/
│   ├── elasticsearch.yml          # Configuración de Elasticsearch
│   └── kibana.yml                 # Configuración de Kibana
│
├── 📁 logstash/
│   └── pipeline/
│       ├── input.conf             # Fuentes de ingesta (Filebeat, Suricata)
│       ├── filter.conf            # Normalización y parseo de logs
│       └── output.conf            # Salida a Elasticsearch
│
├── 📁 suricata/
│   ├── suricata.yaml              # Configuración principal del IDS
│   └── rules/
│       ├── local.rules            # Reglas personalizadas del proyecto
│       └── nmap-detection.rules   # Reglas específicas para escaneo Nmap
│
├── 📁 agents/
│   ├── agent_detector.py          # Agente 1: Detección con reglas Sigma
│   ├── agent_investigator.py      # Agente 2: Investigación con LLM
│   ├── sigma_rules/
│   │   ├── ssh_bruteforce.yml     # Regla Sigma para fuerza bruta SSH
│   │   └── port_scan.yml          # Regla Sigma para reconocimiento Nmap
│   ├── prompts/
│   │   └── investigator.txt       # Prompt estructurado para el LLM
│   ├── requirements.txt
│   └── Dockerfile
│
├── 📁 dashboard/
│   ├── app.py                     # Servidor Flask del panel de supervisión
│   ├── templates/
│   │   └── supervisor.html        # UI del operador humano
│   └── Dockerfile
│
├── 📁 sigma-rules/                # Reglas Sigma comunitarias de referencia
│
├── 📁 logs/                       # Logs del laboratorio (gitignored)
│
└── 📁 docs/
    ├── arquitectura.md            # Documentación técnica
    ├── legal.md                   # Marco legal (Ley 25.326 / 26.388)
    └── casos-de-prueba.md         # 3 casos de ataque simulado
```

---

## ✅ Requisitos Previos

### Sistema operativo recomendado
**Parrot OS** (o cualquier distribución Debian/Ubuntu). El sistema fue diseñado y probado en Parrot OS por su integración nativa con herramientas de seguridad.

### Hardware mínimo
| Recurso | Mínimo | Recomendado |
|---|---|---|
| RAM | 8 GB | **16 GB** |
| CPU | 4 núcleos | 6+ núcleos |
| Disco | 20 GB libres | 40 GB SSD |

### Software requerido
```bash
docker --version        # 24.0+
docker compose version  # 2.0+
python3 --version       # 3.10+
git --version           # 2.0+
```

---

## 🚀 Instalación y Ejecución

### 1. Clonar el repositorio

```bash
git clone https://github.com/Ferrari25/ainsight-siem.git
cd ainsight-siem
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
# Editar .env con tu configuración
```

### 3. Ajuste del sistema para Elasticsearch

```bash
# Requerido por Elasticsearch en Linux
sudo sysctl -w vm.max_map_count=262144

# Para que persista entre reinicios
echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
```

### 4. Levantar el stack completo

```bash
docker compose up -d
```

### 5. Verificar que todo está corriendo

```bash
docker compose ps
```

Esperá aproximadamente 60 segundos y accedé a:

| Servicio | URL |
|---|---|
| **Kibana** (interfaz principal) | http://localhost:5601 |
| **Elasticsearch** (API) | http://localhost:9200 |
| **Dashboard Supervisor** | http://localhost:8080 |

### 6. Comandos útiles

```bash
# Apagar el stack (conserva datos)
docker compose down

# Apagar y resetear completamente
docker compose down -v

# Ver logs en tiempo real
docker compose logs -f

# Ver logs de un servicio específico
docker compose logs -f elasticsearch

# Reiniciar un servicio
docker compose restart kibana

# Entrar a un contenedor
docker exec -it ainsight-elasticsearch bash
```

---

## 🤖 Agentes de IA

### Agente 1 — Detector (Sin LLM)

Lógica determinista basada en **reglas Sigma**. Monitorea Elasticsearch cada 30 segundos y publica eventos sospechosos en la cola Redis.

```bash
# Ejecutar el agente detector
cd agents/
pip install -r requirements.txt
python3 agent_detector.py
```

**Tecnologías**: `elasticsearch-py`, `redis-py`, `sigma-cli`

### Agente 2 — Investigador (Con LLM)

Consume eventos de Redis, consulta el historial de la IP atacante en Elasticsearch, y llama a un LLM local (Ollama) para generar un reporte en lenguaje natural.

```bash
# Instalar Ollama (LLM local)
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3

# Ejecutar el agente investigador
python3 agent_investigator.py
```

**Tecnologías**: `ollama`, `elasticsearch-py`, `redis-py`

**Salida del Agente 2 (ejemplo)**:

```json
{
  "ip": "192.168.1.45",
  "attack_type": "Port Scan (Nmap)",
  "severity": "HIGH",
  "confidence": 0.94,
  "explanation": "Se detectaron 1.240 intentos de conexión a puertos distintos en 18 segundos desde la IP interna 192.168.1.45. El patrón es consistente con un escaneo SYN tipo Nmap. La IP tiene 0 intentos previos registrados en los últimos 30 días.",
  "recommended_action": "Aislar el host de la red. Bloquear IP en el firewall perimetral.",
  "requires_approval": true
}
```

---

## 📊 Dashboard de Supervisión

El panel de supervisión permite al operador humano:

- Ver todas las alertas activas con su severidad y análisis del LLM
- **Aprobar o rechazar** cada acción propuesta por el sistema
- Consultar el historial de decisiones tomadas
- Exportar reportes de incidentes

> ⚠️ Toda acción automática sobre la red requiere aprobación explícita del supervisor. Esto es un requisito de diseño derivado de la **Ley 25.326** de Protección de Datos Personales.

---

## ⚖️ Marco Legal

Este proyecto fue diseñado respetando el marco legal argentino vigente:

### Ley 25.326 — Protección de Datos Personales
- Los logs pueden contener datos personales (IPs, nombres de usuario). El sistema los almacena en infraestructura local, sin transferencia a servicios externos.
- Toda acción automatizada sobre un usuario requiere supervisión humana documentada.
- El modelo LLM se ejecuta **100% localmente** (Ollama) para garantizar la privacidad de los datos procesados.

### Ley 26.388 — Delitos Informáticos
- Los ataques simulados se realizan exclusivamente en entornos de laboratorio aislados (VMs en red privada).
- El sistema no accede a redes externas sin autorización expresa.
- La documentación del proyecto deja constancia explícita del marco ético y de las condiciones de uso.

---

## 🗓️ Hoja de Ruta

| Fase | Período | Estado | Entregables |
|---|---|---|---|
| **Diagnóstico** | Junio 2025 | ✅ Completado | Relevamiento, análisis de riesgos, marco legal |
| **Planificación** | Julio 2025 | 🔄 En curso | Arquitectura, diseño de agentes, VAN/TIR |
| **Ejecución** | Ago–Oct 2025 | ⏳ Pendiente | Lab ELK + Suricata, Agente 1, Agente 2, Dashboard |
| **Evaluación** | Noviembre 2025 | ⏳ Pendiente | 3 casos de prueba, métricas, presentación final |

---

## 👥 Equipo - A corregir ##

| Integrante | Rol |
|---|---|
| [Nombre] | Infraestructura Docker + Pipeline ELK |
| [Nombre] | Agentes de IA (Python + LLM) |
| [Nombre] | Dashboard supervisor + Documentación |

**Institución**: Universidad Tecnológica Nacional R.Delta
**Carrera**: Analista de Sistemas de Información
**Año**: 2026

---

## 📄 Licencia

Este proyecto es de uso académico. Todos los derechos reservados © 2026.

---

<p align="center">
  Construido con Elastic SIEM · Python · Docker · IA Local (Ollama)
</p>
