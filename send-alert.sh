#!/bin/bash
# Leemos el archivo, quitamos los saltos de línea para evitar errores y lo enviamos
DATA=$(cat example-alert.json)
redis-cli -p 6379 RPUSH ainsight:alerts "$DATA"
