import serial
import csv
import pynmea2
from pyproj import Proj, Transformer

# GPS Serial Port (adjust if needed: /dev/ttyUSB0 or /dev/serial0)
port = "/dev/serial0"
ser = serial.Serial(port, baudrate=9600, timeout=1)

# Grid spacing in meters
GRID_SPACING = 1.0  

# UTM projection (zone depends on your location, adjust if needed)
# For India (central region) → Zone 43
proj_wgs84 = Proj(proj='latlong', datum='WGS84')
proj_utm = Proj(proj='utm', zone=43, datum='WGS84')
transformer = Transformer.from_proj(proj_wgs84, proj_utm)

# Function to read a single GPS point
def get_gps_point():
    while True:
        data = ser.readline().decode('ascii', errors='replace')
        if data.startswith("$GPGGA"):
            msg = pynmea2.parse(data)
            if msg.lat and msg.lon:
                return (msg.latitude, msg.longitude)

# Step 1: Record 4 corners
corners = []
with open("corners.csv", mode="w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Corner No", "Latitude", "Longitude"])

    for i in range(1, 5):
        input(f"\n👉 Move to corner {i} and press Enter to record...")
        lat, lon = get_gps_point()
        corners.append((lat, lon))
        writer.writerow([i, lat, lon])
        print(f"✅ Corner {i} saved: LAT={lat:.6f}, LNG={lon:.6f}")

print("\nAll 4 corners recorded.")

# Step 2: Convert corners to X-Y
xy_corners = [transformer.transform(lon, lat) for lat, lon in corners]
xs = [x for x, y in xy_corners]
ys = [y for x, y in xy_corners]

x_min, x_max = min(xs), max(xs)
y_min, y_max = min(ys), max(ys)

print(f"\n📐 Field bounds (meters): X=[{x_min:.2f}, {x_max:.2f}], Y=[{y_min:.2f}, {y_max:.2f}]")

# Step 3: Generate grid waypoints
waypoints = []
for x in range(int(x_min), int(x_max), int(GRID_SPACING)):
    for y in range(int(y_min), int(y_max), int(GRID_SPACING)):
        waypoints.append((x, y))

# Step 4: Save waypoints to CSV
with open("waypoints.csv", mode="w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["X (m)", "Y (m)"])
    writer.writerows(waypoints)

print(f"\n✅ Generated {len(waypoints)} waypoints. Saved to waypoints.csv")
