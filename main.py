from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderUnavailable
import sys

def get_decimal_from_dms(dms, ref):
    """Konversi DMS ke desimal"""
    degrees = dms[0][0] / dms[0][1]
    minutes = dms[1][0] / dms[1][1] / 60.0
    seconds = dms[2][0] / dms[2][1] / 3600.0
    
    decimal = degrees + minutes + seconds
    if ref in ['S', 'W']:
        decimal = -decimal
    return decimal

def get_exif_gps(image_path):
    try:
        image = Image.open(image_path)
        exif_data = image._getexif()
        
        if not exif_data:
            return None, None
        
        gps_info = None
        for tag, value in exif_data.items():
            decoded = TAGS.get(tag, tag)
            if decoded == 'GPSInfo':
                gps_info = value
                break
        
        if not gps_info:
            return None, None
        
        lat = None
        lon = None
        
        # GPS Latitude
        if GPSTAGS.get(2) in gps_info and GPSTAGS.get(1) in gps_info:
            lat_dms = gps_info[GPSTAGS.get(2)]
            lat_ref = gps_info[GPSTAGS.get(1)]
            lat = get_decimal_from_dms(lat_dms, lat_ref)
        
        # GPS Longitude
        if GPSTAGS.get(4) in gps_info and GPSTAGS.get(3) in gps_info:
            lon_dms = gps_info[GPSTAGS.get(4)]
            lon_ref = gps_info[GPSTAGS.get(3)]
            lon = get_decimal_from_dms(lon_dms, lon_ref)
        
        return lat, lon
    
    except Exception as e:
        print(f"Error baca EXIF: {e}")
        return None, None

def reverse_geocode(lat, lon):
    geolocator = Nominatim(user_agent="foto_lokasi_script_v2026")
    
    try:
        location = geolocator.reverse((lat, lon), exactly_one=True, timeout=10)
        if location:
            return location.address
        else:
            return "Lokasi tidak ditemukan di database"
    except GeocoderTimedOut:
        return "Timeout: Server lambat, coba lagi nanti"
    except GeocoderUnavailable:
        return "Gagal konek ke Nominatim (cek internet)"
    except Exception as e:
        return f"Error geocoding: {e}"

# Jalankan script
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Cara pakai: python lokasi_foto.py nama_foto.jpg")
        print("Contoh: python lokasi_foto.py IMG_2025.jpg")
        sys.exit(1)
    
    foto_path = sys.argv[1]
    print(f"Memproses: {foto_path}")
    
    lat, lon = get_exif_gps(foto_path)
    
    if lat is not None and lon is not None:
        print(f"\nKoordinat GPS ditemukan:")
        print(f"  Latitude : {lat:.6f}")
        print(f"  Longitude: {lon:.6f}")
        
        print("\nMencari alamat (menggunakan Nominatim/OpenStreetMap)...")
        alamat = reverse_geocode(lat, lon)
        print(f"Alamat: {alamat}")
    else:
        print("Foto ini tidak punya data GPS (EXIF kosong atau sudah dihapus).")
        print("Coba foto lain yang diambil langsung dari kamera HP tanpa di-compress via WA/IG.")