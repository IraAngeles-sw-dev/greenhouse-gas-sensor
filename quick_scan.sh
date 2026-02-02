#!/bin/bash

# Quick Modbus Device Scanner
# Scans most common configurations quickly

DEVICE=${1:-/dev/ttyUSB0}

echo "=========================================="
echo "Quick Modbus Device Scanner"
echo "Device: $DEVICE"
echo "=========================================="
echo ""

# Check prerequisites
if [ ! -e "$DEVICE" ]; then
    echo "ERROR: Device $DEVICE not found!"
    exit 1
fi

if ! command -v mbpoll &> /dev/null; then
    echo "ERROR: mbpoll not installed"
    echo "Install with: sudo apt-get install mbpoll"
    exit 1
fi

echo "Scanning common configurations..."
echo ""

# Test most common settings
FOUND=0

for slave in {1..247}; do
    for baud in 9600 19200 115200; do
        for parity in none even; do
            echo -n "Testing: Slave=$slave, Baud=$baud, Parity=$parity ... "
            
            result=$(timeout 2 mbpoll -a $slave -b $baud -P $parity -t 3 -r 1 -c 1 -1 $DEVICE 2>&1)
            
            if echo "$result" | grep -q "^\["; then
                echo "FOUND!"
                echo ""
                echo "=========================================="
                echo "DEVICE FOUND!"
                echo "Slave ID: $slave"
                echo "Baud Rate: $baud"
                echo "Parity: $parity"
                echo "Response: $result"
                echo "=========================================="
                echo ""
                
                # Test register addresses
                echo "Testing register addresses..."
                for reg in 0 1 100 1000 40001 40100; do
                    result=$(timeout 2 mbpoll -a $slave -b $baud -P $parity -t 3 -r $reg -c 1 -1 $DEVICE 2>&1)
                    if echo "$result" | grep -q "^\["; then
                        echo "  Register $reg: VALID - $result"
                    fi
                done
                
                FOUND=1
                exit 0
            else
                echo "No response"
            fi
        done
    done
done

if [ $FOUND -eq 0 ]; then
    echo ""
    echo "No device found with common settings."
    echo "Try running full_scan.sh for comprehensive scan."
fi


