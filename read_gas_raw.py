#!/usr/bin/env python3
"""
Read raw gas sensor data showing register values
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

def read_gas_value_raw(instrument, channel_name, value_addr, point_addr, unit_addr):
    """Read gas value with raw register data"""
    try:
        # Read value register
        value_reg = instrument.read_registers(value_addr, 1, functioncode=3)[0]
        
        # Read decimal point register
        point_reg = instrument.read_registers(point_addr, 1, functioncode=3)[0]
        
        # Read unit register
        if unit_addr > 0:
            unit_reg = instrument.read_registers(unit_addr, 1, functioncode=3)[0]
        else:
            unit_reg = 0
        
        # Calculate actual value
        actual_value = value_reg * (0.1 ** point_reg)
        
        # Unit mapping
        unit_map = {
            0: "PPM", 1: "%LEL", 2: "%VOL", 3: "mg/m3", 4: "pphm",
            5: "g/m3", 6: "none", 7: "ug/m3", 8: "ppb", 9: "nmol"
        }
        unit = unit_map.get(unit_reg, f"unknown({unit_reg})")
        
        print(f"\n{channel_name}:")
        print(f"  Value Addr: 0x{value_addr:04X} = {value_reg} (0x{value_reg:04X})")
        print(f"  Point Addr: 0x{point_addr:04X} = {point_reg}")
        print(f"  Unit  Addr: 0x{unit_addr:04X} = {unit_reg} ({unit})")
        print(f"  Calculated: {value_reg} × 0.1^{point_reg} = {actual_value:.2f} {unit}")
        
        return actual_value, unit
        
    except Exception as e:
        print(f"\n{channel_name}: ERROR - {e}")
        return None, None

def main(port='/dev/ttyUSB0', slave_addr=1, baudrate=9600):
    """Read raw gas sensor data"""
    
    print("=" * 70)
    print("Empaer Multi-Channel Gas Sensor - RAW Data Reader")
    print("=" * 70)
    print(f"Port: {port}, Slave: {slave_addr}, Baud: {baudrate}")
    
    try:
        # Create instrument
        instrument = minimalmodbus.Instrument(port, slave_addr)
        instrument.serial.baudrate = baudrate
        instrument.serial.bytesize = 8
        instrument.serial.parity = minimalmodbus.serial.PARITY_NONE
        instrument.serial.stopbits = 1
        instrument.serial.timeout = 3.0
        instrument.close_port_after_each_call = True
        instrument.debug = False  # Set to True for even more detail
        
        # Channel configuration
        channels = [
            {
                "name": "CO2 (Channel 1)",
                "value_addr": 0x0155,
                "point_addr": 0x011F,
                "unit_addr": 0x0121
            },
            {
                "name": "N2O (Channel 2)",
                "value_addr": 0x01AB,
                "point_addr": 0x0175,
                "unit_addr": 0x0177
            },
            {
                "name": "CH4 (Channel 3)",
                "value_addr": 0x0201,
                "point_addr": 0x01CB,
                "unit_addr": 0x01CD
            }
        ]
        
        while True:
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n{'=' * 70}")
            print(f"Timestamp: {timestamp}")
            print("=" * 70)
            
            for ch in channels:
                read_gas_value_raw(
                    instrument,
                    ch["name"],
                    ch["value_addr"],
                    ch["point_addr"],
                    ch["unit_addr"]
                )
            
            print(f"\n{'=' * 70}")
            print("Press Ctrl+C to stop...")
            time.sleep(3)
            
    except KeyboardInterrupt:
        print("\n\nStopped by user")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    port = sys.argv[1] if len(sys.argv) > 1 else '/dev/ttyUSB0'
    sys.exit(main(port))

# Made with Bob
