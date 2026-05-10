## Simular un ataque de prueba

### Opción A — Log falso via Elasticsearch (prueba del pipeline completo)
```bash
curl -X POST "http://localhost:9200/syslog-auth-$(date +%Y.%m.%d)/_bulk" \
  -H "Content-Type: application/json" \
  -d '
{"index":{}}
{"message":"Failed password for root from 192.168.1.100 port 22 ssh2","program":"sshd","host":{"name":"192.168.1.100"},"@timestamp":"'$(date -u +%Y-%m-%dT%H:%M:%S.000Z)'"}
{"index":{}}
{"message":"Failed password for root from 192.168.1.100 port 22 ssh2","program":"sshd","host":{"name":"192.168.1.100"},"@timestamp":"'$(date -u +%Y-%m-%dT%H:%M:%S.000Z)'"}
{"index":{}}
{"message":"Failed password for root from 192.168.1.100 port 22 ssh2","program":"sshd","host":{"name":"192.168.1.100"},"@timestamp":"'$(date -u +%Y-%m-%dT%H:%M:%S.000Z)'"}
{"index":{}}
{"message":"Failed password for admin from 192.168.1.100 port 22 ssh2","program":"sshd","host":{"name":"192.168.1.100"},"@timestamp":"'$(date -u +%Y-%m-%dT%H:%M:%S.000Z)'"}
{"index":{}}
{"message":"Failed password for admin from 192.168.1.100 port 22 ssh2","program":"sshd","host":{"name":"192.168.1.100"},"@timestamp":"'$(date -u +%Y-%m-%dT%H:%M:%S.000Z)'"}
{"index":{}}
{"message":"Invalid user test from 192.168.1.100 port 22 ssh2","program":"sshd","host":{"name":"192.168.1.100"},"@timestamp":"'$(date -u +%Y-%m-%dT%H:%M:%S.000Z)'"}
'
```
El Agente Detector lo detecta en el próximo ciclo (máx 30 segundos) y publica en Redis.

### Opción B — Alerta directa a Redis (prueba del Agente 2 y Dashboard)
```bash
# Severidad MEDIUM (comportamiento sospechoso pero no crítico)
redis-cli -p 6379 RPUSH ainsight:alerts \
  '{"type":"ssh_bruteforce","src_ip":"10.0.0.5","attempts":3,"severity":"MEDIUM","timestamp":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'","message":"SSH intentos fallidos: 3 intentos desde 10.0.0.5"}'

# Severidad CRITICAL (ataque masivo)
redis-cli -p 6379 RPUSH ainsight:alerts \
  '{"type":"ssh_bruteforce","src_ip":"172.16.0.23","attempts":15,"severity":"CRITICAL","timestamp":"'$(date -u +%Y-%m-%dT%H:%M:%SZ)'","message":"SSH brute force masivo: 15 intentos desde 172.16.0.23"}'
```