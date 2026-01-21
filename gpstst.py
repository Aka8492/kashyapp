import serial
from time import sleep

# Set up serial connection (adjust port if needed, e.g., /dev/serial0 for UART0)
ser = serial.Serial('/dev/serial0', baudrate=9600, timeout=1)

while True:
    if ser.in_waiting > 0:
        line = ser.readline().decode('utf-8', errors='ignore').strip()
        print(line)
    sleep(0.5)
