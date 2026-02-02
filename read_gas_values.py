#!/usr/bin/env python3
"""
Read actual gas values from CO2, N2O, and CH4 sensors
Based on the Empaer multi-channel gas sensor protocol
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

def read_gas_value(instrument, channel_name, value_addr, point_addr, unit_addr):
    """Read gas value, decimal point, and unit from sensor"""
    try:
        # Read value
        value_reg = instrument.read_registers(value_addr, 1, functioncode=3)[0]
        
        # Read decimal point position
        point_reg = instrument.read_registers(point_addr, 1, functioncode=3)[0]
        
        # Calculate actual value
        actual_value = value_reg * (0.1 ** point_reg)
        
        # Read unit (if not temperature/humidity)
        if unit_addr > 0:
            unit_reg = instrument.read_registers(unit_addr, 1, functioncode=3)[0]
            unit_map = {
                0: "PPM",
                1: "%LEL",
                2: "%VOL",
                3: "mg/m3",
                4: "pphm",
                5: "g/m3",
                6: "none",
                7: "ug/m3",
                8: "ppb",
                9: "nmol"
            }
            unit = unit_map.get(unit_reg, f"unknown({unit_reg})")
        else:
            unit = "none"
        
        print(f"{channel_name:8s}: {actual_value:10.2f} {unit}")
        return actual_value, unit
        
    except Exception as e:
        print(f"{channel_name:8s}: Error - {e}")
        return None, None

def main(port='/dev/ttyUSB0', slave_addr=1, baudrate=9600):
    """Read gas values from all configured sensors"""
    
    print("=" * 60)
    print("Empaer Multi-Channel Gas Sensor - Value Reader")
    print("=" * 60)
    print(f"Port: {port}, Slave: {slave_addr}, Baud: {baudrate}")
    print("-" * 60)
    
    try:
        # Create instrument instance
        instrument = minimalmodbus.Instrument(port, slave_addr)
        instrument.serial.baudrate = baudrate
        instrument.serial.bytesize = 8
        instrument.serial.parity = minimalmodbus.serial.PARITY_NONE
        instrument.serial.stopbits = 1
        instrument.serial.timeout = 3.0
        instrument.close_port_after_each_call = True
        
        # Channel addresses based on your sensor configuration
        # Channel 1: CO2
        # Channel 2: N2O
        # Channel 3: CH4
        
        channels = [
            {
                "name": "CO2",
                "value_addr": 0x0155,   # 341 decimal
                "point_addr": 0x011F,   # 287 decimal
                "unit_addr": 0x0121     # 289 decimal
            },
            {
                "name": "N2O",
                "value_addr": 0x01AB,   # 427 decimal
                "point_addr": 0x0175,   # 373 decimal
                "unit_addr": 0x0177     # 375 decimal
            },
            {
                "name": "CH4",
                "value_addr": 0x0201,   # 513 decimal
                "point_addr": 0x01CB,   # 459 decimal
                "unit_addr": 0x01CD     # 461 decimal
            }
        ]
        
        print("\nReading gas sensor values...")
        print("-" * 60)
        
        while True:
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n[{timestamp}]")
            
            for ch in channels:
                read_gas_value(
                    instrument,
                    ch["name"],
                    ch["value_addr"],
                    ch["point_addr"],
                    ch["unit_addr"]
                )
            
            print("-" * 60)
            time.sleep(2)  # Read every 2 seconds
            
    except KeyboardInterrupt:
        print("\n\nStopped by user")
    except Exception as e:
        print(f"\nError: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    port = sys.argv[1] if len(sys.argv) > 1 else '/dev/ttyUSB0'
    sys.exit(main(port))

# Made with Bob
