#!/usr/bin/env python3
"""
WiFi Network Scanner Module
Scans for nearby WiFi networks and returns network information
"""

import subprocess
import re
import time
from scapy.all import *


class WiFiScanner:
    def __init__(self, interface):
        self.interface = interface
        self.networks = {}
        
    def scan(self, duration=30):
        """
        Scan for WiFi networks using scapy
        :param duration: Scanning duration in seconds
        :return: List of discovered networks
        """
        print(f"[*] Scanning on {self.interface} for {duration} seconds...")
        
        def packet_handler(packet):
            if packet.haslayer(Dot11Beacon):
                # Get BSSID (MAC address of AP)
                bssid = packet[Dot11].addr2
                
                # Get SSID
                try:
                    ssid = packet[Dot11Elt].info.decode('utf-8')
                except:
                    ssid = "Hidden"
                
                # Get channel
                try:
                    channel = int(ord(packet[Dot11Elt:3].info))
                except:
                    channel = 0
                
                # Get signal strength
                try:
                    signal = packet.dBm_AntSignal
                except:
                    signal = -100
                
                # Add to networks dictionary
                if bssid not in self.networks:
                    self.networks[bssid] = {
                        'ssid': ssid,
                        'bssid': bssid,
                        'channel': channel,
                        'power': signal,
                        'encryption': self.get_encryption(packet)
                    }
        
        # Start sniffing
        try:
            sniff(iface=self.interface, prn=packet_handler, timeout=duration, store=False)
        except Exception as e:
            print(f"[!] Scanning error: {e}")
        
        # Convert to list and sort by signal strength
        networks_list = list(self.networks.values())
        networks_list.sort(key=lambda x: x['power'], reverse=True)
        
        return networks_list
    
    def get_encryption(self, packet):
        """Determine encryption type from beacon packet"""
        try:
            crypto = set()
            p = packet[Dot11Elt]
            
            while isinstance(p, Dot11Elt):
                if p.ID == 48:  # RSN (WPA2)
                    crypto.add("WPA2")
                elif p.ID == 221 and p.info.startswith(b'\x00P\xf2\x01\x01\x00'):  # WPA
                    crypto.add("WPA")
                p = p.payload
            
            if not crypto:
                if packet.sprintf("{Dot11Beacon:%Dot11Beacon.cap%}").find('privacy') != -1:
                    crypto.add("WEP")
                else:
                    crypto.add("OPEN")
            
            return '/'.join(crypto) if crypto else "OPEN"
        except:
            return "Unknown"
    
    def scan_with_airodump(self, duration=30):
        """
        Alternative scanning method using airodump-ng
        More reliable on some systems
        """
        print(f"[*] Scanning with airodump-ng for {duration} seconds...")
        
        # Create temporary CSV file
        temp_file = "/tmp/wpass_scan"
        
        try:
            # Run airodump-ng
            proc = subprocess.Popen(
                ['airodump-ng', self.interface, '-w', temp_file, '--output-format', 'csv'],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            
            time.sleep(duration)
            proc.terminate()
            proc.wait()
            
            # Parse CSV file
            networks = self.parse_airodump_csv(temp_file + "-01.csv")
            
            # Cleanup
            import os
            for f in os.listdir('/tmp'):
                if f.startswith('wpass_scan'):
                    os.remove(f'/tmp/{f}')
            
            return networks
            
        except Exception as e:
            print(f"[!] Airodump scanning error: {e}")
            return []
    
    def parse_airodump_csv(self, csv_file):
        """Parse airodump-ng CSV output"""
        networks = []
        
        try:
            with open(csv_file, 'r') as f:
                lines = f.readlines()
                
                # Find start of AP section
                ap_start = 0
                for i, line in enumerate(lines):
                    if 'BSSID' in line and 'ESSID' in line:
                        ap_start = i + 1
                        break
                
                # Parse APs
                for line in lines[ap_start:]:
                    if not line.strip() or 'Station' in line:
                        break
                    
                    parts = line.split(',')
                    if len(parts) >= 14:
                        bssid = parts[0].strip()
                        channel = parts[3].strip()
                        power = parts[8].strip()
                        encryption = parts[5].strip()
                        ssid = parts[13].strip()
                        
                        if bssid and bssid != 'BSSID':
                            networks.append({
                                'ssid': ssid if ssid else 'Hidden',
                                'bssid': bssid,
                                'channel': channel,
                                'power': power,
                                'encryption': encryption
                            })
        
        except Exception as e:
            print(f"[!] CSV parsing error: {e}")
        
        return networks
