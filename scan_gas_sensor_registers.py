#!/usr/bin/env python3
"""
Gas Sensor Register Scanner
Scans for valid Modbus registers on your gas sensor
Device Address: 0x0A (decimal 10)
"""

import serial
import time

SERIAL_PORT = '/dev/ttyUSB0'
BAUDRATE = 9600
DEVICE_ADDR = 0x0A  # Your gas sensor address

def calculate_modbus_crc(data):
    """Calculate Modbus RTU CRC16"""
    crc = 0xFFFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x0001:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc.to_bytes(2, byteorder='little')

def create_read_command(device_addr, function_code, register_addr, num_registers=1):
    """Create Modbus RTU read command"""
    data = bytes([device_addr, function_code]) + \
           register_addr.to_bytes(2, byteorder='big') + \
           num_registers.to_bytes(2, byteorder='big')
    crc = calculate_modbus_crc(data)
    return data + crc

def send_command(ser, command):
    """Send command and read response"""
    ser.reset_input_buffer()
    ser.reset_output_buffer()
    ser.write(command)
    time.sleep(0.1)
    
    if ser.in_waiting > 0:
        response = ser.read(ser.in_waiting)
        return response
    return None

def is_error_response(response):
    """Check if response is a Modbus error"""
    if len(response) < 3:
        return True, "Too short"
    
    function_code = response[1]
    if function_code & 0x80:  # Error bit set
        error_code = response[2]
        error_names = {
            0x01: "ILLEGAL FUNCTION",
            0x02: "ILLEGAL DATA ADDRESS",
            0x03: "ILLEGAL DATA VALUE",
            0x04: "SLAVE DEVICE FAILURE"
        }
        return True, error_names.get(error_code, f"Error 0x{error_code:02X}")
    return False, "OK"

def scan_registers(ser, start_addr=0, end_addr=100, function_code=0x03):
    """Scan range of register addresses"""
    print(f"\n{'='*70}")
    print(f"Scanning registers 0x{start_addr:04X} to 0x{end_addr:04X}")
    print(f"Device Address: 0x{DEVICE_ADDR:02X}, Function Code: 0x{function_code:02X}")
    print(f"{'='*70}")
    
    valid_registers = []
    
    for reg_addr in range(start_addr, end_addr + 1):
        command = create_read_command(DEVICE_ADDR, function_code, reg_addr, 1)
        response = send_command(ser, command)
        
        if response:
            is_error, error_msg = is_error_response(response)
            
            if not is_error:
                # Valid response!
                print(f"✓ Register 0x{reg_addr:04X} (decimal {reg_addr:4d}): {response.hex(' ').upper()}")
                
                # Parse data
                if len(response) >= 5:
                    byte_count = response[2]
                    if len(response) >= 3 + byte_count + 2:
                        data = response[3:3+byte_count]
                        if len(data) >= 2:
                            value = int.from_bytes(data[0:2], byteorder='big')
                            print(f"  → Value: {value} (0x{value:04X})")
                
                valid_registers.append(reg_addr)
            elif "ILLEGAL DATA ADDRESS" not in error_msg:
                # Other errors (not just invalid address)
                print(f"  Register 0x{reg_addr:04X}: {error_msg}")
        
        # Progress indicator every 10 registers
        if (reg_addr - start_addr + 1) % 10 == 0:
            print(f"  ... scanned {reg_addr - start_addr + 1} registers")
        
        time.sleep(0.05)  # Small delay between requests
    
    return valid_registers

def main():
    """Main scanning function"""
    print("="*70)
    print("Gas Sensor Register Scanner")
    print(f"Device Address: 0x{DEVICE_ADDR:02X} (decimal {DEVICE_ADDR})")
    print("="*70)
    
    # Open serial port
    try:
        ser = serial.Serial(
            port=SERIAL_PORT,
            baudrate=BAUDRATE,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=1,
            xonxoff=False,
            rtscts=False,
            dsrdtr=False
        )
        print(f"✓ Connected to {SERIAL_PORT} @ {BAUDRATE} baud\n")
    except Exception as e:
        print(f"✗ Failed to open port: {e}")
        return
    
    try:
        # Scan common register ranges
        print("\nScanning common register ranges...")
        
        all_valid = []
        
        # Range 1: 0x0000 - 0x0064 (0-100)
        print("\n1. Scanning 0x0000 - 0x0064 (Function 0x03: Read Holding Registers)")
        valid = scan_registers(ser, 0, 100, 0x03)
        all_valid.extend([(r, 0x03) for r in valid])
        
        # Range 2: 0x0000 - 0x0064 (0-100) with Function 0x04
        print("\n2. Scanning 0x0000 - 0x0064 (Function 0x04: Read Input Registers)")
        valid = scan_registers(ser, 0, 100, 0x04)
        all_valid.extend([(r, 0x04) for r in valid])
        
        # Range 3: 0x1000 - 0x1064 (4096-4196)
        print("\n3. Scanning 0x1000 - 0x1064 (Function 0x03)")
        valid = scan_registers(ser, 0x1000, 0x1064, 0x03)
        all_valid.extend([(r, 0x03) for r in valid])
        
        # Summary
        print(f"\n{'='*70}")
        print("SCAN RESULTS")
        print(f"{'='*70}")
        
        if all_valid:
            print(f"\n✓ Found {len(all_valid)} valid register(s):\n")
            for reg_addr, func_code in all_valid:
                func_name = "Read Holding" if func_code == 0x03 else "Read Input"
                print(f"  Register 0x{reg_addr:04X} (decimal {reg_addr:4d}) - Function 0x{func_code:02X} ({func_name})")
            
            print(f"\n{'='*70}")
            print("NEXT STEPS")
            print(f"{'='*70}")
            print("Use these registers to read your gas sensor data.")
            print("Example command to read first valid register:")
            if all_valid:
                reg, func = all_valid[0]
                cmd = create_read_command(DEVICE_ADDR, func, reg, 1)
                print(f"  Hex: {cmd.hex(' ').upper()}")
        else:
            print("\n✗ No valid registers found in scanned ranges.")
            print("\nTroubleshooting:")
            print("1. Check device address is correct (currently 0x0A)")
            print("2. Verify sensor is powered and connected")
            print("3. Check sensor documentation for register map")
            print("4. Try different register ranges")
        
    except KeyboardInterrupt:
        print("\n\nScan interrupted by user")
    except Exception as e:
        print(f"\n✗ Error during scan: {e}")
    finally:
        ser.close()
        print("\n✓ Port closed")

if __name__ == "__main__":
    main()

# Made with Bob
