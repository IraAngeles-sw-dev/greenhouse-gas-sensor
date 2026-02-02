#!/usr/bin/env python3
"""
Modbus Error Code Decoder
Analyzes the responses from your gas sensor
"""

def decode_modbus_response(hex_response):
    """Decode Modbus RTU response and explain error codes"""
    
    print("="*60)
    print("MODBUS RESPONSE ANALYSIS")
    print("="*60)
    
    # Parse the responses you received
    responses = {
        "Command 1 (Read Holding Registers)": "01 83 02 c0 f1",
        "Command 2 (Read Input Registers)": "01 84 01 82 c0"
    }
    
    for cmd_name, response in responses.items():
        print(f"\n{cmd_name}")
        print(f"Response: {response}")
        
        bytes_list = response.split()
        device_addr = int(bytes_list[0], 16)
        function_code = int(bytes_list[1], 16)
        
        print(f"  Device Address: 0x{device_addr:02X} (decimal: {device_addr})")
        print(f"  Function Code: 0x{function_code:02X} (decimal: {function_code})")
        
        # Check if it's an error response
        if function_code & 0x80:  # Error bit is set
            original_function = function_code & 0x7F
            error_code = int(bytes_list[2], 16)
            
            print(f"  ⚠ ERROR RESPONSE!")
            print(f"  Original Function Code: 0x{original_function:02X}")
            print(f"  Error Code: 0x{error_code:02X} (decimal: {error_code})")
            
            # Decode error code
            error_descriptions = {
                0x01: "ILLEGAL FUNCTION - The function code is not supported by the device",
                0x02: "ILLEGAL DATA ADDRESS - The register address does not exist",
                0x03: "ILLEGAL DATA VALUE - The data value is not allowed",
                0x04: "SLAVE DEVICE FAILURE - Unrecoverable error in the device",
                0x05: "ACKNOWLEDGE - Device needs more time to process",
                0x06: "SLAVE DEVICE BUSY - Device is busy processing another command",
                0x07: "NEGATIVE ACKNOWLEDGE - Device cannot perform the function",
                0x08: "MEMORY PARITY ERROR - Parity error in extended memory",
            }
            
            if error_code in error_descriptions:
                print(f"  Meaning: {error_descriptions[error_code]}")
            else:
                print(f"  Meaning: Unknown error code")
            
            # Provide specific guidance
            if error_code == 0x02:
                print(f"\n  💡 SOLUTION:")
                print(f"     The register address 0x0000 doesn't exist in your sensor.")
                print(f"     You need to find the correct register addresses.")
                print(f"     Check your gas sensor's manual for:")
                print(f"     - Valid register addresses")
                print(f"     - Register map documentation")
                print(f"     - Example Modbus commands")
            elif error_code == 0x01:
                print(f"\n  💡 SOLUTION:")
                print(f"     Function code 0x{original_function:02X} is not supported.")
                print(f"     Try different function codes:")
                print(f"     - 0x03: Read Holding Registers")
                print(f"     - 0x04: Read Input Registers")
                print(f"     - 0x06: Write Single Register")
        else:
            print(f"  ✓ Valid response (not an error)")
    
    print("\n" + "="*60)
    print("RECOMMENDATIONS")
    print("="*60)
    print("""
Your gas sensor is responding correctly via RS485!
The connection is working, but you're getting Modbus error codes.

Error 0x83 (Function 0x03 + 0x80) with error code 0x02:
  → Register address 0x0000 doesn't exist for function 0x03

Error 0x84 (Function 0x04 + 0x80) with error code 0x01:
  → Function code 0x04 might not be supported, or wrong address

NEXT STEPS:
1. Find your gas sensor's manual/datasheet
2. Look for the Modbus register map
3. Identify the correct register addresses for:
   - Gas concentration reading
   - Sensor status
   - Configuration registers

COMMON GAS SENSOR REGISTER ADDRESSES:
- Some sensors use 0x0001, 0x0002, etc.
- Some use 0x0064 (decimal 100) and above
- Some use 0x1000 and above

Would you like me to create a script that scans for valid registers?
""")

if __name__ == "__main__":
    decode_modbus_response("")

# Made with Bob
