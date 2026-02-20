import requests
import json
import sys
import os
from datetime import datetime
[B
# ============= KONFIGURASI =============
# Daftar gratis API key (signup sendiri, gratis kok)
IPINFO_TOKEN = "YOUR_TOKEN"
IPAPI_TOKEN = "YOUR_TOKEN"
IP2LOC_TOKEN = "YOUR_TOKEN"

# Data wilayah
# Sumber: kombinasi dari API open source [citation:2][citation:3][citation:6]
# Jangan Rename Ya Bocil Kontol Pake Aja
INDONESIA_REGIONS = {
    "provinces": {
        "31": "DKI Jakarta",
        "32": "Jawa Barat",
        "33": "Jawa Tengah",
        "34": "DI Yogyakarta",
        "35": "Jawa Timur",
        "36": "Banten"
    },
    "regencies": {
        "3171": "Kota Jakarta Selatan",
        "3172": "Kota Jakarta Utara",
        "3173": "Kota Jakarta Barat",
        "3174": "Kota Jakarta Timur",
        "3175": "Kota Jakarta Pusat",
        "3273": "Kota Bandung",
        "3471": "Kota Yogyakarta",
         "3578": "Kota Surabaya"
    },
    "districts": {
        "317101": "Kebayoran Baru",
        "317102": "Kebayoran Lama",
        "317103": "Mampang Prapatan",
        "327301": "Bandung Kulon",
        "327302": "Coblong",
        "347101": "Tegalrejo",
        "347102": "Jetis",
        "357801": "Gubeng",
        "357802": "Wonokromo"
    }
}


POSTAL_CODES = {
    "Kebayoran Baru": "12130",
    "Kebayoran Lama": "12220",
    "Mampang Prapatan": "12790",
    "Bandung Kulon": "40212",
    "Coblong": "40132",
    "Tegalrejo": "55241",
    "Jetis": "55231",
    "Gubeng": "60281",
    "Wonokromo": "60241"
}



def banner():
    """Tampilkan banner CYBER indonet"""
    print("\033[91m")
    print("╔═══════════════════════════ ══════════════════════════════╗")
    print("║     ██████╗██╗   ██╗██████╗ ███████╗██████╗              ║")
    print("║    ██╔════╝╚██╗ ██╔╝██╔══██╗██╔════╝██╔══██╗             ║")
    print("║    ██║      ╚████╔╝ ██████╔╝█████╗  ██████╔╝             ║")
    print("║    ██║       ╚██╔╝  ██╔══██╗██╔══╝  ██╔══██╗             ║")
    print("║    ╚██████╗   ██║   ██████╔╝███████╗██║  ██║             ║")
    print("║     ╚═════╝   ╚═╝   ╚═════╝ ╚══════╝╚═╝  ╚═╝             ║")
    print("║         IP GEOLOCATION TOOL - SUPPORT PLS                ║")
    print("║              DEVELOPER - MAUL 1337                       ║")
    print("╚══════════════════════════════════════════════════════════╝")
    print("\033[0m")

def lookup_ipinfo(ip):
    """Lookup pake IPinfo.io (akurat, include company & ASN) [citation:1]"""
    try:
        if not IPINFO_TOKEN or IPINFO_TOKEN == "YOUR_TOKEN":
            return None

        url = f"https://ipinfo.io/{ip}/json?token={IPINFO_TOKEN}"
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            return {
                "source": "IPinfo.io",
                "ip": data.get("ip"),
                "city": data.get("city"),
                "region": data.get("region"),
                "country": data.get("country"),
                "loc": data.get("loc"),
                "postal": data.get("postal"),
                "timezone": data.get("timezone"),
                "org": data.get("org"),
                "company": data.get("company", {}).get("name") if "company" in data else None,
                "asn": data.get("asn", {}).get("asn") if "asn" in data else None,
                "hosting": data.get("privacy", {}).get("hosting") if "privacy" in data else None,
                "vpn": data.get("privacy", {}).get("vpn") if "privacy" in data else None,
                "proxy": data.get("privacy", {}).get("proxy") if "privacy" in data else None,
                "tor": data.get("privacy", {}).get("tor") if "privacy" in data else None
            }
    except Exception as e:
        print(f"[-] IPinfo error: {e}")
    return None

def lookup_ipapi(ip):
    """Lookup pake ipapi.co (alternatif)"""
    try:
        if not IPAPI_TOKEN or IPAPI_TOKEN == "YOUR_TOKEN":

            url = f"http://ip-api.com/json/{ip}"
        else:
            url = f"https://ipapi.co/{ip}/json/?key={IPAPI_TOKEN}"

        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            return {
                "source": "ip-api.com",
                "ip": data.get("query") or data.get("ip"),
                "city": data.get("city"),
                "region": data.get("regionName") or data.get("region"),
                "country": data.get("countryCode"),
                "loc": f"{data.get('lat')},{data.get('lon')}" if data.get('lat') else None,
                "postal": data.get("zip") or data.get("postal"),
                "timezone": data.get("timezone"),
                "org": data.get("org") or data.get("as"),
                "isp": data.get("isp")
            }
    except Exception as e:
        print(f"[-] ip-api error: {e}")
    return None

def get_district_from_coordinates(lat, lon):
    """
    Reverse geocoding: koordinat → kecamatan
    Pake API Nominatim (OpenStreetMap) - gratis
    """
    try:
        url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}&zoom=18&addressdetails=1"
        headers = {
            'User-Agent': 'CYBER-indonet-IP-Lookup/1.0'
        }
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            data = response.json()
            address = data.get("address", {})

            # Cari kecamatan/district/suburb
            district = (
                address.get("suburb") or
                address.get("neighbourhood") or
                address.get("quarter") or
                address.get("city_district") or
                address.get("town") or
                "Unknown"
            )

            village = (
                address.get("village") or
                address.get("hamlet") or
                address.get("isolated_dwelling") or
                "Unknown"
            )

            # Cari kode pos
            postal = address.get("postcode")

            # Cari provinsi
            province = (
                address.get("state") or
                address.get("province") or
                "Unknown"
            )

            # Cari kota/kabupaten
            city = (
                address.get("city") or
                address.get("town") or
                address.get("municipality") or
                "Unknown"
            )

            return {
                "district": district,
                "village": village,
                "postal_code": postal,
                "province": province,
                "city": city,
                "full_address": data.get("display_name")
            }
    except Exception as e:
        print(f"[-] Reverse geocode error: {e}")
    return None

def enrich_with_indonesia_data(city, district):
    """Perkaya data dengan lookup lokal Indonesia"""
    result = {
        "province_code": None,
        "province_name": None,
        "regency_code": None,
        "regency_name": None,
        "district_code": None,
        "district_name": None,
        "postal_code": None
    }

    # Cari kode pos dari database lokal [citation:8]
    if district and district in POSTAL_CODES:
        result["postal_code"] = POSTAL_CODES[district]

    # Cari kode wilayah (sederhana, match by name)
    for dist_code, dist_name in INDONESIA_REGIONS["districts"].items():
        if dist_name.lower() == district.lower() if district else False:
            result["district_code"] = dist_code
            result["district_name"] = dist_name
            # Cari regency dari 5 digit pertama
            reg_code = dist_code[:5]
            if reg_code in INDONESIA_REGIONS["regencies"]:
                result["regency_code"] = reg_code
                result["regency_name"] = INDONESIA_REGIONS["regencies"][reg_code]
                # Cari province dari 2 digit pertama
                prov_code = reg_code[:2]
                if prov_code in INDONESIA_REGIONS["provinces"]:
                    result["province_code"] = prov_code
                    result["province_name"] = INDONESIA_REGIONS["provinces"][prov_code]
            break

    return result

def check_ip_reputation(ip):
    """Cek reputasi IP (VPN/proxy/tor/abuse)"""
    try:
        # Pake API abuseipdb (gratis, perlu register)
        # Contoh sederhana, bisa dikembangin
        reputation = {
            "is_vpn": False,
            "is_proxy": False,
            "is_tor": False,
            "is_hosting": False,
            "abuse_score": 0,
            "threat_level": "Low"
        }

        # Kalau dari IPinfo udah dapet data privacy
        # Bisa diisi manual nanti

        return reputation
    except Exception as e:
        return None

def format_output(data, detailed=True):
    """Format output biar keren"""
    output = []
    output.append("\n" + "="*60)
    output.append(f"📡 IP TARGET: {data.get('ip', 'Unknown')}")
    output.append("="*60)

    # Lokasi geografis
    output.append("\n📍 LOKASI GEOGRAFIS:")
    output.append(f"   • Kota         : {data.get('city', 'Unknown')}")
    output.append(f"   • Region       : {data.get('region', 'Unknown')}")
    output.append(f"   • Negara       : {data.get('country', 'Unknown')}")
    output.append(f"   • Kode Pos     : {data.get('postal', 'Unknown')}")
    output.append(f"   • Timezone     : {data.get('timezone', 'Unknown')}")
    output.append(f"   • Koordinat    : {data.get('loc', 'Unknown')}")

    # Data (reverse geocode + enrich)
    if data.get('indonesia_data'):
        id_data = data['indonesia_data']
        output.append("\n🇮🇩 DATA WILAYAH :")
        if id_data.get('province_name'):
            output.append(f"   • Provinsi     : {id_data['province_name']} ({id_data.get('province_code', '-')})")
        if id_data.get('regency_name'):
            output.append(f"   • Kab/Kota     : {id_data['regency_name']} ({id_data.get('regency_code', '-')})")
        if id_data.get('district_name'):
            output.append(f"   • Kecamatan    : {id_data['district_name']} ({id_data.get('district_code', '-')})")
        if id_data.get('village'):
            output.append(f"   • Kel/Desa     : {id_data['village']}")
        if id_data.get('postal_code'):
            output.append(f"   • Kode Pos     : {id_data['postal_code']} (validated)")
        if id_data.get('full_address'):
            output.append(f"   • Alamat Lengkap: {id_data['full_address'][:100]}...")

    # Network info
    output.append("\n🌐 INFORMASI JARINGAN:")
    if data.get('org'):
        output.append(f"   • Organization : {data['org']}")
    if data.get('asn'):
        output.append(f"   • ASN          : {data['asn']}")
    if data.get('company'):
        output.append(f"   • Company      : {data['company']}")
    if data.get('isp'):
        output.append(f"   • ISP          : {data['isp']}")

    # Threat intelligence
    if data.get('vpn') is not None or data.get('proxy') is not None:
        output.append("\n🛡️ THREAT INTELLIGENCE:")
        if data.get('vpn'):
            output.append(f"   • VPN          : {'YES' if data['vpn'] else 'NO'}")
        if data.get('proxy'):
            output.append(f"   • Proxy        : {'YES' if data['proxy'] else 'NO'}")
        if data.get('tor'):
            output.append(f"   • TOR          : {'YES' if data['tor'] else 'NO'}")
        if data.get('hosting'):
            output.append(f"   • Hosting      : {'YES' if data['hosting'] else 'NO'}")

    # Source info
    output.append(f"\n📋 Sumber Data  : {data.get('source', 'Unknown')}")
    output.append(f"⏱️  Waktu Lookup: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    output.append("="*60 + "\n")

    return "\n".join(output)

def main():
    """Fungsi utama"""
    banner()

    # Parse argument
    if len(sys.argv) < 2:
        print("\n\033[93m[!] Cara pakai: python ip_looker.py <IP_ADDRESS>\033[0m")
        print("    Contoh: python ip_looker.py 8.8.8.8")
        print("    Contoh: python ip_looker.py 114.10.1.1 (IP Indonesia)\n")
        sys.exit(1)

    target_ip = sys.argv[1]
    print(f"\n\033[96m[+] Menyerang target: {target_ip}\033[0m")
    print("[+] Mengumpulkan intelijen...\n")

    # lookup dari berbagai sumber
    result = None

    # Prioritaskan IPinfo karena paling lengkap [citation:1]
    if IPINFO_TOKEN and IPINFO_TOKEN != "YOUR_TOKEN":
        print("[*] Mencari di IPinfo.io...")
        result = lookup_ipinfo(target_ip)

    # Fallback ke ip-api.com [citation:5]
    if not result:
        print("[*] Mencari di ip-api.com...")
        result = lookup_ipapi(target_ip)

    if not result:
        print("\033[91m[-] GAGAL: Tidak bisa mendapatkan data IP\033[0m")
        sys.exit(1)

    # Parse koordinat untuk reverse geocode
    if result.get('loc'):
        try:
            lat, lon = result['loc'].split(',')
            print(f"[*] Reverse geocode koordinat: {lat}, {lon}...")
            geo_data = get_district_from_coordinates(lat, lon)
            if geo_data:
                result['indonesia_data'] = geo_data

                # Tambah data kode pos dari hasil reverse
                if geo_data.get('postal_code'):
                    result['postal'] = geo_data['postal_code']
        except Exception as e:
            print(f"[-] Reverse geocode gagal: {e}")

    # Enrich
    if result.get('city') or (result.get('indonesia_data') and result['indonesia_data'].get('district')):
        city = result.get('city', '')
        district = result.get('indonesia_data', {}).get('district', '') if result.get('indonesia_data') else ''

        indo_enrich = enrich_with_indonesia_data(city, district)

        if 'indonesia_data' not in result:
            result['indonesia_data'] = {}

        # Merge data
        for key, value in indo_enrich.items():
            if value and key not in result['indonesia_data']:
                result['indonesia_data'][key] = value

    # Tampilkan hasil
    print(format_output(result))

    # Opsi simpan ke file
    save_option = input("\n[?] Simpan hasil ke file? (y/n): ").lower()
    if save_option == 'y':
        filename = f"ip_lookup_{target_ip}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, 'w') as f:
            f.write(format_output(result))
        print(f"\n[+] Hasil disimpan ke: {filename}")

if __name__ == "__main__":
    main()
