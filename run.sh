#!/bin/bash

echo "===== SDN Network Delay Measurement Demo ====="

# Kill old Mininet sessions
echo "[*] Cleaning previous Mininet runs..."
sudo mn -c > /dev/null 2>&1

# Start POX controller in background
echo "[*] Starting POX controller..."
cd pox
python3 pox.py forwarding.l2_learning > /dev/null 2>&1 &
POX_PID=$!
cd ..

sleep 2

echo "[*] Starting Mininet..."

sudo mn --custom topo.py --topo mytopo --controller=remote << EOF

h1 echo "===== Running Delay Measurement Tool ====="
h1 python3 delay_measure.py

exit
EOF

# Kill POX after execution
echo "[*] Stopping POX controller..."
kill $POX_PID

echo "===== Demo Completed Successfully ====="
