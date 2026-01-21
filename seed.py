import lpgpio
import time

# Pin configuration
servo_pin = 29  # Use GPIO5 (supports hardware PWM)

# Initialize GPIO
h = lpgpio.gpiochip_open(0)  # Open GPIO chip 0

# Set hardware PWM: channel, frequency, duty cycle in nanoseconds
PWM_FREQ_HZ = 50
PWM_PERIOD_NS = int(1e9 // PWM_FREQ_HZ)

print("Starting MG996R servo rotation (Clockwise only)...")
print("Press CTRL+C to stop.\n")

try:
    while True:
        # Set duty cycle for clockwise rotation (typically for MG996R continuous rotation)
        duty_ns = PWM_PERIOD_NS * 5 // 100  # 5% duty cycle
        lpgpio.gpiochip_pwm(h, servo_pin, PWM_FREQ_HZ, duty_ns)
        print("Rotating Clockwise...")
        time.sleep(1)

except KeyboardInterrupt:
    print("\nStopping motor...")
    duty_ns = PWM_PERIOD_NS * 75 // 1000  # 7.5% duty cycle (stop/neutral for continuous)
    lpgpio.gpiochip_pwm(h, servo_pin, PWM_FREQ_HZ, duty_ns)
    time.sleep(0.5)
    lpgpio.gpiochip_pwm(h, servo_pin, 0, 0)  # Stop PWM
    lpgpio.gpiochip_close(h)                 # Clean up
    print("Motor stopped. GPIO cleaned up.")

