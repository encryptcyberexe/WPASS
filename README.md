# WPASS - WiFi Penetration Testing Automation Suite

## ⚠️ YASAL UYARI / LEGAL DISCLAIMER

**TÜRKÇE:**
Bu araç SADECE yasal penetrasyon testleri ve eğitim amaçlıdır. Bu aracı kullanmadan önce:
- Yazılı izin almanız GEREKLİDİR
- Sadece kendi ağlarınızda veya test ortamlarında kullanın
- Yetkisiz kullanım Türk Ceza Kanunu'na göre SUÇ teşkil eder
- Geliştirici hiçbir kötüye kullanımdan sorumlu değildir

**ENGLISH:**
This tool is ONLY for legal penetration testing and educational purposes. Before using this tool:
- Written permission is REQUIRED
- Use only on your own networks or authorized test environments
- Unauthorized use is ILLEGAL and may result in prosecution
- The developer is NOT responsible for any misuse

## 🎯 Özellikler / Features

1. **WiFi Network Scanner** - Çevredeki ağları tarar
2. **Deauthentication Attack** - Seçili SSID'den kullanıcıları düşürür
3. **Evil Twin AP** - Sahte erişim noktası oluşturur
4. **Captive Portal** - Gerçekçi WiFi şifre giriş portalı
5. **Packet Sniffer** - Paket yakalama ve analiz
6. **Credential Harvester** - Yakalanan kimlik bilgilerini çıkarır
7. **Automated Workflow** - Tüm süreci otomatikleştirir

## 📋 Gereksinimler / Requirements

### Linux (Önerilen: Kali Linux)
```bash
# Sistem paketleri
sudo apt update
sudo apt install -y python3 python3-pip aircrack-ng hostapd dnsmasq apache2

# Python kütüphaneleri
pip3 install scapy netifaces psutil
```

### Wireless Interface
- Monitor mode destekleyen WiFi adaptörü gereklidir
- Örnek: Alfa AWUS036ACH, TP-Link TL-WN722N v1

## 🚀 Kurulum / Installation

```bash
git clone <repository-url>
cd WPASS
chmod +x wpass.py
sudo python3 wpass.py
```

## 💻 Kullanım / Usage

### Otomatik Mod (Automated Mode)
```bash
sudo python3 wpass.py --auto
```

### Manuel Mod (Manual Mode)
```bash
sudo python3 wpass.py --manual
```

### Sadece Scan
```bash
sudo python3 wpass.py --scan-only
```

## 🏗️ Proje Yapısı / Project Structure

```
WPASS/
├── wpass.py              # Ana program
├── modules/
│   ├── scanner.py        # WiFi tarayıcı
│   ├── deauth.py         # Deauth saldırısı
│   ├── evil_twin.py      # Sahte AP oluşturucu
│   ├── sniffer.py        # Paket yakalama
│   └── harvester.py      # Kimlik bilgisi çıkarma
├── web/
│   ├── index.html        # Captive portal
│   ├── style.css         # Portal stilleri
│   └── script.js         # Portal JavaScript
├── config/
│   ├── hostapd.conf      # hostapd yapılandırması
│   └── dnsmasq.conf      # DHCP yapılandırması
└── logs/
    └── captured_creds.txt # Yakalanan kimlik bilgileri
```

## 🔒 Güvenlik Notları / Security Notes

- Tool'u sadece izole test ortamında kullanın
- Yakalanan verileri güvenli bir şekilde saklayın
- Test sonrası tüm logları temizleyin
- Network interface'lerini normal moda döndürün

## 📝 Lisans / License

Educational purposes only - Use at your own risk

## 🤝 Katkıda Bulunma / Contributing

Bu proje eğitim amaçlıdır. Geliştirmeler için pull request gönderebilirsiniz.
