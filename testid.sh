# !/bin/bash
for slave in {1..247}; do
  echo "Testing slave ID: $slave"
  mbpoll -a $slave -b 115200 -P none -t 3 -r 1 -c 1 /dev/ttyUSB0
done
