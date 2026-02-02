#!/bin/bash
# Empaer Multi-Channel Gas Sensor - mbpoll Commands
# Usage: ./mbpoll_commands.sh [port] [slave_address]

PORT=${1:-/dev/ttyUSB0}
SLAVE=${2:-1}
BAUD=9600

echo "=========================================="
echo "Empaer Gas Sensor - mbpoll Commands"
echo "=========================================="
echo "Port: $PORT"
echo "Slave Address: $SLAVE"
echo "Baudrate: $BAUD"
echo "=========================================="

# Function to read gas channel
read_gas_channel() {
    local name=$1
    local value_addr=$2
    local point_addr=$3
    local unit_addr=$4
    
    echo ""
    echo "--- $name ---"
    
    # Read value register
    echo "Value (addr $value_addr):"
    mbpoll -a $SLAVE -b $BAUD -P none -t 4:hex -r $value_addr -c 1 -1 $PORT
    
    # Read decimal point register
    echo "Decimal Point (addr $point_addr):"
    mbpoll -a $SLAVE -b $BAUD -P none -t 4:hex -r $point_addr -c 1 -1 $PORT
    
    # Read unit register
    echo "Unit (addr $unit_addr):"
    mbpoll -a $SLAVE -b $BAUD -P none -t 4:hex -r $unit_addr -c 1 -1 $PORT
}

# CO2 (Channel 1)
# Value: 0x0155 = 341 decimal
# Point: 0x011F = 287 decimal  
# Unit:  0x0121 = 289 decimal
read_gas_channel "CO2 (Channel 1)" 341 287 289

# N2O (Channel 2)
# Value: 0x01AB = 427 decimal
# Point: 0x0175 = 373 decimal
# Unit:  0x0177 = 375 decimal
read_gas_channel "N2O (Channel 2)" 427 373 375

# CH4 (Channel 3)
# Value: 0x0201 = 513 decimal
# Point: 0x01CB = 459 decimal
# Unit:  0x01CD = 461 decimal
read_gas_channel "CH4 (Channel 3)" 513 459 461

echo ""
echo "=========================================="
echo "Unit Mapping:"
echo "  0 = PPM"
echo "  1 = %LEL"
echo "  2 = %VOL"
echo "  3 = mg/m3"
echo "  4 = pphm"
echo "  5 = g/m3"
echo "  6 = none"
echo "  7 = ug/m3"
echo "  8 = ppb"
echo "  9 = nmol"
echo "=========================================="

# Made with Bob
