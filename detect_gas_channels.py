#!/usr/bin/env python3
"""
Detect which channel has CH4, N2O, and CO2 on Empaer Multi-Channel Gas Sensor
This script reads the gas type configuration from each channel and identifies
the channel numbers for CH4, N2O, and CO2.
"""

import serial
import struct
import time
import sys

def calculate_crc16(data):
    """Calculate MODBUS RTU CRC16"""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc

def read_modbus_registers(ser, slave_addr, start_reg, count):
    """Read MODBUS holding registers"""
    # Build request: slave_addr, function_code(0x03), start_reg_high, start_reg_low, count_high, count_low
    request = bytearray([
        slave_addr,
        0x03,  # Read Holding Registers
        (start_reg >> 8) & 0xFF,
        start_reg & 0xFF,
        (count >> 8) & 0xFF,
        count & 0xFF
    ])
    
    # Add CRC
    crc = calculate_crc16(request)
    request.append(crc & 0xFF)
    request.append((crc >> 8) & 0xFF)
    
    # Send request
    ser.write(request)
    time.sleep(0.1)
    
    # Read response
    response = ser.read(1000)
    
    if len(response) < 5:
        return None
    
    # Parse response: slave_addr, function_code, byte_count, data..., crc_low, crc_high
    if response[0] != slave_addr or response[1] != 0x03:
        return None
    
    byte_count = response[2]
    data = response[3:3+byte_count]
    
    # Convert bytes to 16-bit registers
    registers = []
    for i in range(0, len(data), 2):
        if i+1 < len(data):
            reg_value = (data[i] << 8) | data[i+1]
            registers.append(reg_value)
    
    return registers

def registers_to_ascii(registers):
    """Convert MODBUS registers to ASCII string"""
    result = ""
    for reg in registers:
        high_byte = (reg >> 8) & 0xFF
        low_byte = reg & 0xFF
        
        if high_byte != 0:
            result += chr(high_byte)
        if low_byte != 0:
            result += chr(low_byte)
    
    return result.strip('\x00')

def detect_gas_channels(port='/dev/ttyUSB0', baudrate=9600, slave_addr=1):
    """Detect which channel has which gas type"""
    
    print(f"Opening serial port {port} at {baudrate} baud...")
    print(f"Slave address: {slave_addr}")
    print("=" * 60)
    
    try:
        ser = serial.Serial(
            port=port,
            baudrate=baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1
        )
        
        time.sleep(0.5)  # Let port stabilize
        
        gas_channels = {}
        
        # Check each channel (1-8)
        for channel in range(1, 9):
            # Calculate channel address: 0x0100 + (channel-1) * 86
            channel_addr = 0x0100 + (channel - 1) * 86
            
            print(f"\nChannel {channel} (address 0x{channel_addr:04X} / {channel_addr}):")
            
            # Read 5 registers to get gas name
            registers = read_modbus_registers(ser, slave_addr, channel_addr, 5)
            
            if registers:
                gas_name = registers_to_ascii(registers)
                
                if gas_name:
                    print(f"  Gas Type: {gas_name}")
                    gas_channels[gas_name] = channel
                    
                    # Check if it's one of our target gases
                    if gas_name in ['CH4', 'N2O', 'CO2']:
                        print(f"  ✓ Found target gas!")
                else:
                    print(f"  No gas configured")
            else:
                print(f"  Error reading channel")
            
            time.sleep(0.1)
        
        ser.close()
        
        print("\n" + "=" * 60)
        print("SUMMARY - Target Gas Channels:")
        print("=" * 60)
        
        target_gases = ['CH4', 'N2O', 'CO2']
        found_any = False
        
        for gas in target_gases:
            if gas in gas_channels:
                channel = gas_channels[gas]
                print(f"\n{gas} is on Channel {channel}")
                print(f"  Commands:")
                
                # Calculate register addresses for this channel
                if channel <= 8:
                    # Channel addresses from the code
                    channel_addrs = {
                        1: {'value': 341, 'dot': 287, 'unit': 289},
                        2: {'value': 427, 'dot': 373, 'unit': 375},
                        3: {'value': 513, 'dot': 459, 'unit': 461},
                        4: {'value': 599, 'dot': 545, 'unit': 547},
                        5: {'value': 685, 'dot': 631, 'unit': 633},
                        6: {'value': 771, 'dot': 717, 'unit': 719},
                        7: {'value': 857, 'dot': 803, 'unit': 805},
                        8: {'value': 943, 'dot': 889, 'unit': 891},
                    }
                    
                    addrs = channel_addrs[channel]
                    print(f"    Value:   mbpoll -a {slave_addr} -b {baudrate} -P none -t 4 -r {addrs['value']} -c 1 {port}")
                    print(f"    Decimal: mbpoll -a {slave_addr} -b {baudrate} -P none -t 4 -r {addrs['dot']} -c 1 {port}")
                    print(f"    Unit:    mbpoll -a {slave_addr} -b {baudrate} -P none -t 4 -r {addrs['unit']} -c 1 {port}")
                
                found_any = True
            else:
                print(f"\n{gas}: NOT FOUND")
        
        if not found_any:
            print("\nNo target gases (CH4, N2O, CO2) were detected.")
            print("Available gases:", list(gas_channels.keys()))
        
        print("\n" + "=" * 60)
        
        return gas_channels
        
    except serial.SerialException as e:
        print(f"\nError opening serial port: {e}")
        print("\nTroubleshooting:")
        print("1. Check if device exists: ls -l /dev/ttyUSB*")
        print("2. Fix permissions: sudo chmod 666 /dev/ttyUSB0")
        print("3. Or add user to dialout group: sudo usermod -a -G dialout $USER")
        return None
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Detect gas sensor channels')
    parser.add_argument('--port', default='/dev/ttyUSB0', help='Serial port (default: /dev/ttyUSB0)')
    parser.add_argument('--baud', type=int, default=9600, help='Baud rate (default: 9600)')
    parser.add_argument('--addr', type=int, default=1, help='MODBUS slave address (default: 1)')
    
    args = parser.parse_args()
    
    detect_gas_channels(args.port, args.baud, args.addr)

# Made with Bob
