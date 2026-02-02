#!/usr/bin/env python3
"""
Simple Modbus RTU test script for gas sensor
Tests basic communication with the Empaer multi-channel gas sensor
"""

import sys
import time

try:
    import minimalmodbus
except ImportError:
    print("Installing minimalmodbus...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "minimalmodbus"])
    import minimalmodbus

def test_modbus_connection(port='/dev/ttyUSB0', slave_addr=1, baudrate=9600):
    """Test Modbus RTU connection to gas sensor"""
    
    print(f"Testing Modbus RTU connection:")
    print(f"  Port: {port}")
    print(f"  Slave Address: {slave_addr}")
    print(f"  Baudrate: {baudrate}")
    print(f"  Parity: None")
    print(f"  Data bits: 8")
    print(f"  Stop bits: 1")
    print("-" * 50)
    
    try:
        # Create instrument instance
        instrument = minimalmodbus.Instrument(port, slave_addr)
        instrument.serial.baudrate = baudrate
        instrument.serial.bytesize = 8
        instrument.serial.parity = minimalmodbus.serial.PARITY_NONE
        instrument.serial.stopbits = 1
        instrument.serial.timeout = 3.0  # 3 second timeout
        instrument.close_port_after_each_call = True
        instrument.debug = True
        
        print("\n1. Testing connection by reading channel 1 address (0x0100)...")
        try:
            # Try to read 5 registers from address 0x0100 (channel 1 gas name)
            result = instrument.read_registers(0x0100, 5, functioncode=3)
            print(f"   SUCCESS! Read registers: {result}")
            
            # Convert to ASCII
            gas_name = ""
            for reg in result:
                high_byte = (reg >> 8) & 0xFF
                low_byte = reg & 0xFF
                if high_byte != 0:
                    gas_name += chr(high_byte)
                if low_byte != 0:
                    gas_name += chr(low_byte)
            
            print(f"   Gas name: '{gas_name.strip()}'")
            
            # Now scan all 8 channels
            print("\n2. Scanning all 8 channels...")
            for ch in range(1, 9):
                channel_addr = 0x0100 + (ch - 1) * 86  # Each channel is 86 registers apart
                try:
                    result = instrument.read_registers(channel_addr, 5, functioncode=3)
                    gas_name = ""
                    for reg in result:
                        high_byte = (reg >> 8) & 0xFF
                        low_byte = reg & 0xFF
                        if high_byte != 0:
                            gas_name += chr(high_byte)
                        if low_byte != 0:
                            gas_name += chr(low_byte)
                    
                    gas_name = gas_name.strip()
                    if gas_name:
                        print(f"   Channel {ch} (0x{channel_addr:04X}): {gas_name}")
                    else:
                        print(f"   Channel {ch} (0x{channel_addr:04X}): Empty")
                except Exception as e:
                    print(f"   Channel {ch} (0x{channel_addr:04X}): Read failed - {e}")
            
            return True
            
        except Exception as e:
            print(f"   FAILED: {e}")
            print("\n2. Trying different slave addresses...")
            
            # Try addresses 1-10
            for addr in range(1, 11):
                try:
                    print(f"   Testing address {addr}...", end=" ")
                    instrument.address = addr
                    result = instrument.read_registers(0x0100, 1, functioncode=3)
                    print(f"SUCCESS! Device found at address {addr}")
                    return True
                except:
                    print("No response")
                    
            return False
            
    except Exception as e:
        print(f"\nERROR: Failed to initialize Modbus: {e}")
        return False

if __name__ == "__main__":
    port = sys.argv[1] if len(sys.argv) > 1 else '/dev/ttyUSB0'
    
    print("=" * 50)
    print("Empaer Gas Sensor Modbus RTU Test")
    print("=" * 50)
    
    if test_modbus_connection(port):
        print("\n✓ Modbus communication working!")
    else:
        print("\n✗ Modbus communication failed!")
        print("\nTroubleshooting:")
        print("1. Check RS485 A/B wiring (try swapping them)")
        print("2. Verify gas sensor is powered on")
        print("3. Confirm slave address (default is usually 1)")
        print("4. Try different baud rates: 4800, 9600, 19200")
        print("5. Check if termination resistor is needed")

# Made with Bob
