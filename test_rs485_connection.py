#!/usr/bin/env python3
"""
RS485 Connection Test Script for CH340 USB Adapter
Fixes the "failed to read modem status: -71" error by properly configuring serial port
Tests communication with gas sensor on Raspberry Pi
"""

import serial
import time
import sys

# Common baud rates to test
BAUD_RATES = [4800, 9600, 19200, 38400, 57600, 115200]

# Serial port device (CH340 typically appears as ttyUSB0)
SERIAL_PORT = '/dev/ttyUSB0'

def test_serial_port(port, baudrate):
    """
    Test serial port connection with proper RS485 settings
    Disables hardware flow control to fix CH340 modem status error
    """
    try:
        print(f"\n{'='*60}")
        print(f"Testing: {port} at {baudrate} baud")
        print(f"{'='*60}")
        
        # Configure serial port with RS485-compatible settings
        ser = serial.Serial(
            port=port,
            baudrate=baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=2,
            xonxoff=False,    # Disable software flow control
            rtscts=False,     # Disable RTS/CTS hardware flow control (CRITICAL!)
            dsrdtr=False      # Disable DTR/DSR flow control (CRITICAL!)
        )
        
        print(f"✓ Port opened successfully")
        print(f"  Port: {ser.port}")
        print(f"  Baudrate: {ser.baudrate}")
        print(f"  Bytesize: {ser.bytesize}")
        print(f"  Parity: {ser.parity}")
        print(f"  Stopbits: {ser.stopbits}")
        print(f"  Timeout: {ser.timeout}s")
        print(f"  Hardware Flow Control (rtscts): {ser.rtscts}")
        print(f"  Software Flow Control (xonxoff): {ser.xonxoff}")
        print(f"  DTR/DSR Flow Control (dsrdtr): {ser.dsrdtr}")
        
        # Clear any existing data in buffers
        ser.reset_input_buffer()
        ser.reset_output_buffer()
        
        # Wait for port to stabilize
        time.sleep(0.5)
        
        # Check if there's any incoming data (passive listening)
        print(f"\n→ Listening for incoming data (5 seconds)...")
        start_time = time.time()
        data_received = False
        
        while time.time() - start_time < 5:
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)
                print(f"✓ Received {len(data)} bytes:")
                print(f"  Hex: {data.hex(' ')}")
                print(f"  ASCII: {data}")
                data_received = True
            time.sleep(0.1)
        
        if not data_received:
            print(f"  No data received (sensor may need a query command)")
        
        # Try sending a simple test command
        # Common gas sensor commands (you may need to adjust based on your sensor)
        test_commands = [
            b'\x01\x03\x00\x00\x00\x01\x84\x0A',  # Modbus RTU: Read holding register
            b'\x01\x04\x00\x00\x00\x01\x31\xCA',  # Modbus RTU: Read input register
            b'READ\r\n',                           # ASCII command
        ]
        
        print(f"\n→ Sending test commands...")
        for i, cmd in enumerate(test_commands, 1):
            print(f"\n  Command {i}: {cmd.hex(' ')}")
            ser.write(cmd)
            time.sleep(0.5)
            
            if ser.in_waiting > 0:
                response = ser.read(ser.in_waiting)
                print(f"  ✓ Response received ({len(response)} bytes):")
                print(f"    Hex: {response.hex(' ')}")
                print(f"    ASCII: {response}")
            else:
                print(f"  ✗ No response")
        
        ser.close()
        print(f"\n✓ Port closed successfully")
        return True
        
    except serial.SerialException as e:
        print(f"✗ Serial Error: {e}")
        return False
    except PermissionError:
        print(f"✗ Permission Error: Run with sudo or add user to dialout group")
        print(f"  Fix: sudo usermod -a -G dialout $USER")
        print(f"  Then logout and login again")
        return False
    except Exception as e:
        print(f"✗ Unexpected Error: {e}")
        return False

def check_port_exists(port):
    """Check if the serial port device exists"""
    import os
    if os.path.exists(port):
        print(f"✓ Port {port} exists")
        return True
    else:
        print(f"✗ Port {port} not found")
        print(f"  Available ports:")
        os.system("ls -l /dev/ttyUSB* /dev/ttyACM* 2>/dev/null || echo '  No USB serial ports found'")
        return False

def main():
    """Main test function"""
    print("="*60)
    print("RS485 Connection Test for CH340 USB Adapter")
    print("Fixes 'failed to read modem status: -71' error")
    print("="*60)
    
    # Check if port exists
    if not check_port_exists(SERIAL_PORT):
        print("\nTroubleshooting:")
        print("1. Check USB connection")
        print("2. Run: dmesg | grep tty")
        print("3. Run: lsusb | grep CH340")
        sys.exit(1)
    
    # Test with different baud rates
    print(f"\nTesting {len(BAUD_RATES)} common baud rates...")
    
    successful_rates = []
    for baudrate in BAUD_RATES:
        if test_serial_port(SERIAL_PORT, baudrate):
            successful_rates.append(baudrate)
        time.sleep(1)  # Wait between tests
    
    # Summary
    print(f"\n{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}")
    if successful_rates:
        print(f"✓ Successfully opened port at: {successful_rates}")
        print(f"\nRecommended settings for your gas sensor:")
        print(f"  Port: {SERIAL_PORT}")
        print(f"  Baudrate: {successful_rates[0]} (try others if no data)")
        print(f"  Data bits: 8")
        print(f"  Parity: None")
        print(f"  Stop bits: 1")
        print(f"  Flow control: None (CRITICAL for RS485!)")
    else:
        print(f"✗ Could not open port successfully")
        print(f"\nTroubleshooting steps:")
        print(f"1. Check permissions: sudo chmod 666 {SERIAL_PORT}")
        print(f"2. Add user to dialout: sudo usermod -a -G dialout $USER")
        print(f"3. Check wiring: A to A+, B to B-")
        print(f"4. Verify sensor power supply")
        print(f"5. Check dmesg: dmesg | tail -20")

if __name__ == "__main__":
    main()

# Made with Bob
