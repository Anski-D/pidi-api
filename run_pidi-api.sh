#!/usr/bin/env bash
# === USER INPUTS ===
LOG=.pidi-api.log
PORT=5000
WEB_SERVER_BIN=.venv/bin/uvicorn
# ===================

if [ -n "$1" ]
then
  PORT=$1
fi

echo "================" | tee -a $LOG
echo "=== PIDI-API ===" | tee -a $LOG
echo "================" | tee -a $LOG

echo "Starting script" | tee -a $LOG
$WEB_SERVER_BIN pidi_api.main:app --host 0.0.0.0 --port "$PORT" >> $LOG 2>&1 &
PID=$!
echo $PID > .pid
echo "Running on port $PORT under process $PID" | tee -a $LOG
echo -e "Use $PWD/stop_pihole_disable.sh to terminate\n" | tee -a $LOG

exit 0
