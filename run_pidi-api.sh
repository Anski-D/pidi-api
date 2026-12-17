#!/usr/bin/env bash
# === USER INPUTS ===
LOG=.pidi-api.log
PORT=5000
# ===================

if [ -n "$1" ]
then
  PORT=$1
fi

echo "================" | tee -a $LOG
echo "=== PIDI-API ===" | tee -a $LOG
echo "================" | tee -a $LOG

echo "Starting script" | tee -a $LOG
fastapi run src/pidi_api/main.py --port "$PORT" >> $LOG 2>&1 &
PID=$!
echo $PID > .pid
echo "Running on port $PORT under process $PID" | tee -a $LOG
echo -e "Use $PWD/stop_pihole_disable.sh to terminate\n" | tee -a $LOG

exit 0
