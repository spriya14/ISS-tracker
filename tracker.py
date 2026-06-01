# pip install sgp4 requests
import requests
from sgp4.api import Satrec, jday
from datetime import datetime, timezone
from skyfield.positionlib import Geocentric
from skyfield.api import Distance, wgs84, load, EarthSatellite

# Pull TLE for ISS from CelesTrak
headers = {'User-Agent': 'Mozilla/5.0'}
url = "https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=TLE"
response = requests.get(url,headers= headers).text.strip().split('\n')
name, line1, line2 = response[0], response[1], response[2]

# Propagate to current time
sat = Satrec.twoline2rv(line1, line2)
now = datetime.now(timezone.utc)
jd, fr = jday(now.year, now.month, now.day, now.hour, now.minute, now.second)
error, position, velocity = sat.sgp4(jd, fr)

print(f"{name} position (TEME frame, km): {position}")
print(f"Velocity (km/s): {velocity}")

# Extracting TEME coordinates
teme_x = position[0]
teme_y = position[1]
teme_z= position[2]

# Creating a position object manually mapped to earth's center
ts = load.timescale()
t = ts.now()
satellite = EarthSatellite(line1, line2, name, ts)
print(satellite.epoch.utc_jpl()) 
geocentric = satellite.at(t)

# Extract latitude, longitude, and height via the WGS84 Geoid
subpoint = wgs84.subpoint(geocentric)

print(f"Latitude: {subpoint.latitude.degrees:.6f}°")
print(f"Longitude: {subpoint.longitude.degrees:.6f}°")
print(f"Altitude: {subpoint.elevation.km:.2f} km")