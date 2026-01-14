#!/usr/bin/env python3
"""
Packet Sniffer Module
Captures network packets for analysis
"""

import time
from scapy.all import *
from datetime import datetime


class PacketSniffer:
    def __init__(self, interface):
        self.interface = interface
        self.packets_captured = 0
        self.is_running = False
        
    def start_sniffing(self, callback=None, filter_str=None):
        """
        Start packet sniffing
        :param callback: Function to call for each packet
        :param filter_str: BPF filter string
        """
        self.is_running = True
        print(f"[*] Starting packet sniffer on {self.interface}")
        
        try:
            if callback:
                sniff(iface=self.interface, prn=callback, store=False, filter=filter_str)
            else:
                sniff(iface=self.interface, prn=self.packet_handler, store=False, filter=filter_str)
        except Exception as e:
            print(f"[!] Sniffing error: {e}")
        finally:
            self.is_running = False
    
    def packet_handler(self, packet):
        """Default packet handler"""
        self.packets_captured += 1
        
        # Print summary every 100 packets
        if self.packets_captured % 100 == 0:
            print(f"[*] Packets captured: {self.packets_captured}")
    
    def stop_sniffing(self):
        """Stop packet sniffing"""
        self.is_running = False
        print(f"[*] Stopped sniffing. Total packets: {self.packets_captured}")
    
    def sniff_http_credentials(self, duration=0):
        """
        Sniff HTTP traffic for credentials
        :param duration: Sniffing duration (0 = continuous)
        """
        print("[*] Sniffing HTTP traffic for credentials...")
        credentials = []
        
        def http_packet_handler(packet):
            if packet.haslayer(Raw):
                payload = str(packet[Raw].load)
                
                # Check for HTTP POST requests
                if 'POST' in payload or 'GET' in payload:
                    # Look for common credential field names
                    keywords = ['password', 'pass', 'pwd', 'username', 'user', 'email', 
                               'login', 'auth', 'key', 'token']
                    
                    for keyword in keywords:
                        if keyword in payload.lower():
                            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            
                            # Extract source and destination
                            src_ip = packet[IP].src if packet.haslayer(IP) else "Unknown"
                            dst_ip = packet[IP].dst if packet.haslayer(IP) else "Unknown"
                            
                            cred_info = {
                                'timestamp': timestamp,
                                'src_ip': src_ip,
                                'dst_ip': dst_ip,
                                'payload': payload[:200]  # First 200 chars
                            }
                            
                            credentials.append(cred_info)
                            print(f"\n[!] Potential credential found!")
                            print(f"    Time: {timestamp}")
                            print(f"    From: {src_ip} -> {dst_ip}")
                            break
        
        try:
            sniff(iface=self.interface, prn=http_packet_handler, 
                  filter="tcp port 80", timeout=duration, store=False)
        except Exception as e:
            print(f"[!] HTTP sniffing error: {e}")
        
        return credentials
    
    def sniff_dns_queries(self, duration=30):
        """
        Sniff DNS queries
        :param duration: Sniffing duration
        """
        print("[*] Sniffing DNS queries...")
        dns_queries = []
        
        def dns_packet_handler(packet):
            if packet.haslayer(DNS) and packet.getlayer(DNS).qr == 0:
                query = packet.getlayer(DNS).qd.qname.decode('utf-8')
                src_ip = packet[IP].src if packet.haslayer(IP) else "Unknown"
                
                if query not in dns_queries:
                    dns_queries.append(query)
                    print(f"[*] DNS Query from {src_ip}: {query}")
        
        try:
            sniff(iface=self.interface, prn=dns_packet_handler, 
                  filter="udp port 53", timeout=duration, store=False)
        except Exception as e:
            print(f"[!] DNS sniffing error: {e}")
        
        return dns_queries
    
    def sniff_handshake(self, target_bssid, duration=60):
        """
        Capture WPA handshake packets
        :param target_bssid: BSSID of target AP
        :param duration: Sniffing duration
        """
        print(f"[*] Capturing WPA handshake for {target_bssid}...")
        handshake_packets = []
        
        def handshake_handler(packet):
            if packet.haslayer(EAPOL):
                # Check if packet is related to target BSSID
                if packet.addr1 == target_bssid or packet.addr2 == target_bssid:
                    handshake_packets.append(packet)
                    print(f"[!] EAPOL packet captured! ({len(handshake_packets)}/4)")
        
        try:
            sniff(iface=self.interface, prn=handshake_handler, 
                  timeout=duration, store=False)
        except Exception as e:
            print(f"[!] Handshake capture error: {e}")
        
        if len(handshake_packets) >= 4:
            print("[✓] Complete handshake captured!")
            # Save handshake to file
            pcap_file = f"/tmp/handshake_{target_bssid.replace(':', '')}.cap"
            wrpcap(pcap_file, handshake_packets)
            print(f"[*] Handshake saved to: {pcap_file}")
            return pcap_file
        else:
            print(f"[!] Incomplete handshake ({len(handshake_packets)}/4 packets)")
            return None
    
    def save_to_pcap(self, packets, filename):
        """
        Save packets to PCAP file
        :param packets: List of packets
        :param filename: Output filename
        """
        try:
            wrpcap(filename, packets)
            print(f"[✓] Packets saved to {filename}")
            return True
        except Exception as e:
            print(f"[!] Error saving PCAP: {e}")
            return False
    
    def analyze_traffic(self, duration=60):
        """
        Analyze network traffic and provide statistics
        :param duration: Analysis duration
        """
        print("[*] Analyzing network traffic...")
        
        stats = {
            'total_packets': 0,
            'protocols': {},
            'top_sources': {},
            'top_destinations': {}
        }
        
        def analyze_handler(packet):
            stats['total_packets'] += 1
            
            # Count protocols
            if packet.haslayer(IP):
                proto = packet[IP].proto
                if proto not in stats['protocols']:
                    stats['protocols'][proto] = 0
                stats['protocols'][proto] += 1
                
                # Track source IPs
                src = packet[IP].src
                if src not in stats['top_sources']:
                    stats['top_sources'][src] = 0
                stats['top_sources'][src] += 1
                
                # Track destination IPs
                dst = packet[IP].dst
                if dst not in stats['top_destinations']:
                    stats['top_destinations'][dst] = 0
                stats['top_destinations'][dst] += 1
        
        try:
            sniff(iface=self.interface, prn=analyze_handler, 
                  timeout=duration, store=False)
        except Exception as e:
            print(f"[!] Analysis error: {e}")
        
        # Print statistics
        print(f"\n[*] Traffic Analysis Results:")
        print(f"    Total Packets: {stats['total_packets']}")
        print(f"\n    Top 5 Source IPs:")
        for ip, count in sorted(stats['top_sources'].items(), 
                               key=lambda x: x[1], reverse=True)[:5]:
            print(f"      {ip}: {count} packets")
        
        print(f"\n    Top 5 Destination IPs:")
        for ip, count in sorted(stats['top_destinations'].items(), 
                               key=lambda x: x[1], reverse=True)[:5]:
            print(f"      {ip}: {count} packets")
        
        return stats
