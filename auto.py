import time


class SerpatineFieldSower:
    """Time-based serpentine field sowing pattern"""
    def __init__(self):
        # ... existing IMU/motor setup ...
        
        # Field parameters (farmer input)
        self.field_length = 0.0      # meters
        self.row_spacing = 2.0       # meters between rows
        self.sowing_speed = 30       # % motor speed
        self.seed_spacing = 5.0      # meters between seeds
        
        # Calculated parameters
        self.row_time = 0.0          # time to cover one row
        self.robot_speed_mps = 0.0   # robot speed in m/s
        self.total_rows = 0
        
    def get_farmer_input(self):
        """Get field parameters from farmer"""
        print("🌾 AUTONOMOUS FIELD SOWING SETUP")
        print("=" * 40)
        
        self.field_length = float(input("Enter field length (meters): "))
        self.row_spacing = float(input("Enter row spacing (meters, default 2.0): ") or "2.0")
        self.sowing_speed = int(input("Enter sowing speed (%, default 30): ") or "30")
        self.seed_spacing = float(input("Enter seed spacing (meters, default 5.0): ") or "5.0")
        
        # Calculate derived parameters
        self.calculate_mission_parameters()
        
        print(f"\n📋 Mission Plan:")
        print(f"   • Field length: {self.field_length}m")
        print(f"   • Row spacing: {self.row_spacing}m") 
        print(f"   • Sowing speed: {self.sowing_speed}%")
        print(f"   • Seeds per row: {int(self.field_length/self.seed_spacing)}")
        print(f"   • Estimated rows: {self.total_rows}")
        print(f"   • Time per row: {self.row_time:.1f} seconds")
        print(f"   • Total mission time: {self.total_rows * self.row_time / 60:.1f} minutes")
    
    def calibrate_robot_speed(self):
        """Calibrate actual robot speed for time calculations"""
        print("\n🔧 SPEED CALIBRATION")
        print("Robot will move 10m to calibrate speed...")
        
        input("Press Enter to start calibration...")
        
        # Reset encoders and measure actual speed
        start_encoder = self.left_encoder_count
        start_time = time.time()
        
        # Move 10m at sowing speed
        self.move_straight_distance(10.0, speed=self.sowing_speed)
        
        end_time = time.time()
        actual_distance = (self.left_encoder_count - start_encoder) * self.DISTANCE_PER_PULSE
        actual_time = end_time - start_time
        
        self.robot_speed_mps = actual_distance / actual_time
        
        print(f"✅ Speed calibrated:")
        print(f"   • Distance: {actual_distance:.2f}m")
        print(f"   • Time: {actual_time:.2f}s") 
        print(f"   • Speed: {self.robot_speed_mps:.3f} m/s")
        
        # Calculate row timing
        self.row_time = self.field_length / self.robot_speed_mps
        print(f"   • Row time: {self.row_time:.1f} seconds")
    
    def calculate_mission_parameters(self):
        """Calculate mission parameters"""
        # Estimate robot speed (will be calibrated)
        estimated_speed_mps = 0.5  # ~0.5 m/s at 30% speed
        self.row_time = self.field_length / estimated_speed_mps
        self.total_rows = int(input(f"How many rows to sow? (auto-calc: {int(100/self.row_spacing)}): ") or str(int(100/self.row_spacing)))
    
    def execute_serpentine_sowing(self):
        """Execute complete serpentine sowing pattern"""
        print("\n🚀 STARTING SERPENTINE SOWING MISSION")
        print("=" * 50)
        
        # Get farmer input
        self.get_farmer_input()
        
        # Calibrate speed
        self.calibrate_robot_speed()
        
        input("\nPress Enter to start sowing mission...")
        
        # Reset heading for first row
        self.imu.reset_heading()
        self.target_heading = 0.0
        
        try:
            for row in range(self.total_rows):
                print(f"\n🌾 SOWING ROW {row + 1}/{self.total_rows}")
                print(f"   Target: {self.field_length}m in {self.row_time:.1f}s")
                
                # Sow one row using time-based movement
                self.sow_row_time_based(row_number=row + 1)
                
                # Move to next row (except last row)
                if row < self.total_rows - 1:
                    print(f"🔄 Moving to next row...")
                    self.move_to_next_row()
                
            print(f"\n🎉 SOWING MISSION COMPLETED!")
            print(f"   • {self.total_rows} rows sown")
            print(f"   • ~{self.total_rows * int(self.field_length/self.seed_spacing)} seeds planted")
            
        except KeyboardInterrupt:
            print(f"\n⚠️ Mission interrupted at row {row + 1}")
            self.motors.stop_motors()
    
    def sow_row_time_based(self, row_number):
        """Sow one row using precise time-based control"""
        # Set target heading for straight line
        self.target_heading = self.imu.get_heading()
        self.pid.reset()
        
        start_time = time.time()
        last_seed_time = 0
        seed_interval = self.seed_spacing / self.robot_speed_mps  # Time between seeds
        
        print(f"🎯 Target heading: {self.target_heading:.1f}° | Seed every {seed_interval:.1f}s")
        
        while True:
            current_time = time.time()
            elapsed = current_time - start_time
            
            # Check if row is complete
            if elapsed >= self.row_time:
                break
            
            # IMU-PID straight line control
            current_heading = self.imu.get_heading()
            correction = self.pid.compute(self.target_heading, current_heading)
            
            left_speed = self.sowing_speed - correction
            right_speed = self.sowing_speed + correction
            
            self.motors.set_motor_speeds(left_speed, right_speed)
            
            # Sow seeds at timed intervals
            if elapsed - last_seed_time >= seed_interval:
                self.sow_seed()
                last_seed_time = elapsed
                seeds_sown = int(elapsed / seed_interval) + 1
                print(f"🌱 Seed {seeds_sown} | {elapsed:.1f}s | {current_heading:.1f}°", end='\r')
            
            time.sleep(0.02)  # 50Hz control
        
        # Stop at end of row
        self.motors.stop_motors()
        
        final_heading = self.imu.get_heading()
        heading_error = abs(self.target_heading - final_heading)
        if heading_error > 180:
            heading_error = 360 - heading_error
        
        print(f"\n✅ Row {row_number} complete! Heading error: {heading_error:.1f}°")
    
    def move_to_next_row(self):
        """Move to next row with 180° turn + lateral movement"""
        print("🔄 Performing 180° turn...")
        
        # 180 degree turn using IMU
        current_heading = self.imu.get_heading()
        target_heading = current_heading + 180
        
        # Normalize heading
        while target_heading > 180:
            target_heading -= 360
        while target_heading < -180:
            target_heading += 360
        
        # Execute turn
        self.turn_to_heading(target_heading)
        
        # Move lateral distance to next row
        print(f"➡️  Moving {self.row_spacing}m to next row...")
        lateral_time = self.row_spacing / self.robot_speed_mps
        
        start_time = time.time()
        self.target_heading = target_heading
        
        while time.time() - start_time < lateral_time:
            current_heading = self.imu.get_heading()
            correction = self.pid.compute(self.target_heading, current_heading)
            
            left_speed = self.sowing_speed - correction
            right_speed = self.sowing_speed + correction
            
            self.motors.set_motor_speeds(left_speed, right_speed)
            time.sleep(0.02)
        
        self.motors.stop_motors()
        print("✅ Positioned for next row")
    
    def turn_to_heading(self, target_heading):
        """Turn to specific heading using IMU"""
        turn_pid = PIDController(kp=2.0, ki=0.0, kd=0.5, output_limit=50)
        
        while True:
            current_heading = self.imu.get_heading()
            error = target_heading - current_heading
            
            # Normalize error
            while error > 180: error -= 360
            while error < -180: error += 360
            
            if abs(error) < 3.0:  # Within 3 degrees
                break
            
            turn_correction = turn_pid.compute(target_heading, current_heading)
            self.motors.set_motor_speeds(-turn_correction, turn_correction)
            time.sleep(0.02)
        
        self.motors.stop_motors()
        print(f"✅ Turn complete: {self.imu.get_heading():.1f}°")
