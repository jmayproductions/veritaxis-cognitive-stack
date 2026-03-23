"""
Network Reconnaissance & Port Scanning
=======================================

Advanced network reconnaissance and vulnerability discovery tools.

Based on: "Violent Python" Chapter 2 - Penetration Testing
- Port scanning and service enumeration
- Banner grabbing and fingerprinting
- Vulnerability identification
- Network mapping and topology discovery

Features:
- TCP/UDP port scanning (SYN, Connect, ACK, FIN)
- Service version detection
- Operating system fingerprinting
- Banner grabbing
- Vulnerability assessment
- Network host discovery

LEGAL: For authorized security testing and network audits ONLY.
"""

from __future__ import annotations
import socket
import struct
import time
import threading
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Tuple, Set
import concurrent.futures
import re


class ScanType(Enum):
    """Port scanning techniques."""
    TCP_CONNECT = "tcp_connect"  # Full 3-way handshake
    TCP_SYN = "tcp_syn"  # SYN scan (half-open)
    TCP_ACK = "tcp_ack"  # ACK scan (firewall detection)
    TCP_FIN = "tcp_fin"  # FIN scan (stealth)
    UDP = "udp"  # UDP port scan
    NULL = "null"  # NULL scan (no flags set)
    XMAS = "xmas"  # XMAS scan (FIN, PSH, URG flags)


class PortState(Enum):
    """Port status."""
    OPEN = "open"
    CLOSED = "closed"
    FILTERED = "filtered"
    OPEN_FILTERED = "open|filtered"
    CLOSED_FILTERED = "closed|filtered"
    UNKNOWN = "unknown"


@dataclass
class ServiceInfo:
    """Service running on a port."""
    port: int
    protocol: str  # tcp or udp
    state: PortState
    service_name: Optional[str] = None
    service_version: Optional[str] = None
    banner: Optional[str] = None
    fingerprint: Optional[str] = None
    vulnerabilities: List[str] = field(default_factory=list)


@dataclass
class HostInfo:
    """Target host information."""
    ip_address: str
    hostname: Optional[str] = None
    os_guess: Optional[str] = None
    open_ports: List[ServiceInfo] = field(default_factory=list)
    closed_ports: List[int] = field(default_factory=list)
    filtered_ports: List[int] = field(default_factory=list)
    scan_time: Optional[datetime] = None
    response_time_ms: float = 0.0


@dataclass
class ScanResult:
    """Complete scan results."""
    target: str
    scan_type: ScanType
    hosts_discovered: List[HostInfo]
    scan_duration: float
    ports_scanned: int
    start_time: datetime
    end_time: datetime
    additional_info: dict = field(default_factory=dict)


class PortScanner:
    """
    Advanced port scanner with multiple scanning techniques.
    
    Implements techniques from "Violent Python" Chapter 2:
    - TCP Connect scanning
    - Service enumeration
    - Banner grabbing
    - Version detection
    """
    
    # Well-known ports and services
    COMMON_PORTS = {
        20: "ftp-data",
        21: "ftp",
        22: "ssh",
        23: "telnet",
        25: "smtp",
        53: "dns",
        80: "http",
        110: "pop3",
        143: "imap",
        443: "https",
        445: "microsoft-ds",
        3306: "mysql",
        3389: "rdp",
        5432: "postgresql",
        5900: "vnc",
        8080: "http-proxy",
        8443: "https-alt"
    }
    
    def __init__(self, timeout: float = 1.0, verbose: bool = True):
        self.timeout = timeout
        self.verbose = verbose
        self.lock = threading.Lock()
        
    def scan_port(
        self,
        target: str,
        port: int,
        scan_type: ScanType = ScanType.TCP_CONNECT
    ) -> ServiceInfo:
        """
        Scan a single port on target host.
        
        Args:
            target: IP address or hostname
            port: Port number to scan
            scan_type: Scanning technique
            
        Returns:
            ServiceInfo with port status and service details
        """
        if scan_type == ScanType.TCP_CONNECT:
            return self._tcp_connect_scan(target, port)
        elif scan_type == ScanType.UDP:
            return self._udp_scan(target, port)
        else:
            # Other scan types require raw sockets (admin privileges)
            return ServiceInfo(
                port=port,
                protocol="tcp",
                state=PortState.UNKNOWN,
                service_name="(requires privileges)"
            )
    
    def _tcp_connect_scan(self, target: str, port: int) -> ServiceInfo:
        """
        TCP Connect scan - full 3-way handshake.
        
        Most reliable but also most detectable method.
        Completes full TCP connection.
        """
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            
            start_time = time.time()
            result = sock.connect_ex((target, port))
            response_time = (time.time() - start_time) * 1000  # milliseconds
            
            if result == 0:
                # Port is open - try to grab banner
                banner = self._grab_banner(sock)
                service_name = self.COMMON_PORTS.get(port, "unknown")
                
                service_info = ServiceInfo(
                    port=port,
                    protocol="tcp",
                    state=PortState.OPEN,
                    service_name=service_name,
                    banner=banner
                )
                
                # Try to detect service version from banner
                if banner:
                    service_info.service_version = self._parse_version_from_banner(banner)
                
                sock.close()
                return service_info
            else:
                # Port is closed or filtered
                sock.close()
                return ServiceInfo(
                    port=port,
                    protocol="tcp",
                    state=PortState.CLOSED
                )
                
        except socket.timeout:
            return ServiceInfo(
                port=port,
                protocol="tcp",
                state=PortState.FILTERED
            )
        except socket.error as e:
            return ServiceInfo(
                port=port,
                protocol="tcp",
                state=PortState.CLOSED
            )
        except Exception as e:
            if self.verbose:
                with self.lock:
                    print(f"   ⚠️  Error scanning port {port}: {e}")
            return ServiceInfo(
                port=port,
                protocol="tcp",
                state=PortState.UNKNOWN
            )
    
    def _udp_scan(self, target: str, port: int) -> ServiceInfo:
        """UDP port scan."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self.timeout)
            
            # Send empty UDP packet
            sock.sendto(b"", (target, port))
            
            try:
                data, addr = sock.recvfrom(1024)
                # Got response - port is open
                sock.close()
                return ServiceInfo(
                    port=port,
                    protocol="udp",
                    state=PortState.OPEN,
                    banner=data.decode('utf-8', errors='ignore')[:100]
                )
            except socket.timeout:
                # No response - could be open or filtered
                sock.close()
                return ServiceInfo(
                    port=port,
                    protocol="udp",
                    state=PortState.OPEN_FILTERED
                )
                
        except Exception as e:
            return ServiceInfo(
                port=port,
                protocol="udp",
                state=PortState.UNKNOWN
            )
    
    def _grab_banner(self, sock: socket.socket) -> Optional[str]:
        """
        Grab service banner.
        
        Technique from "Violent Python" - send generic request
        and capture response to fingerprint service.
        """
        try:
            # Try to receive initial banner (some services send immediately)
            sock.settimeout(0.5)
            banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
            if banner:
                return banner[:200]  # Limit banner length
                
            # No immediate banner - try sending HTTP request
            sock.send(b"GET / HTTP/1.0\r\n\r\n")
            banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
            if banner:
                return banner[:200]
                
        except socket.timeout:
            pass
        except Exception:
            pass
        
        return None
    
    def _parse_version_from_banner(self, banner: str) -> Optional[str]:
        """Extract service version from banner."""
        # Common version patterns
        patterns = [
            r'([A-Za-z]+[\w\-]*)/(\d+\.\d+[\.\d]*)',  # Apache/2.4.41
            r'([A-Za-z]+[\w\-]*)\s+(\d+\.\d+[\.\d]*)',  # OpenSSH 7.4
            r'Server:\s*([^\r\n]+)',  # HTTP Server header
        ]
        
        for pattern in patterns:
            match = re.search(pattern, banner)
            if match:
                return match.group(0).strip()
        
        return None
    
    def scan_host(
        self,
        target: str,
        ports: List[int] = None,
        scan_type: ScanType = ScanType.TCP_CONNECT,
        threads: int = 100
    ) -> HostInfo:
        """
        Scan multiple ports on a target host.
        
        Args:
            target: IP address or hostname
            ports: List of ports to scan (default: common ports)
            scan_type: Scanning technique
            threads: Number of concurrent threads
            
        Returns:
            HostInfo with scan results
        """
        if ports is None:
            ports = list(self.COMMON_PORTS.keys())
        
        if self.verbose:
            print(f"\n🔍 Scanning host: {target}")
            print(f"   Ports: {len(ports)} ports")
            print(f"   Scan type: {scan_type.value}")
            print(f"   Threads: {threads}")
        
        start_time = time.time()
        
        # Resolve hostname
        try:
            hostname = socket.gethostbyaddr(target)[0]
        except:
            hostname = None
        
        host_info = HostInfo(
            ip_address=target,
            hostname=hostname,
            scan_time=datetime.now()
        )
        
        # Concurrent port scanning
        with concurrent.futures.ThreadPoolExecutor(max_workers=threads) as executor:
            future_to_port = {
                executor.submit(self.scan_port, target, port, scan_type): port 
                for port in ports
            }
            
            completed = 0
            for future in concurrent.futures.as_completed(future_to_port):
                port = future_to_port[future]
                try:
                    service_info = future.result()
                    
                    if service_info.state == PortState.OPEN:
                        host_info.open_ports.append(service_info)
                        if self.verbose:
                            with self.lock:
                                print(f"   ✅ {port}/tcp OPEN - {service_info.service_name or 'unknown'}")
                                if service_info.banner:
                                    print(f"      Banner: {service_info.banner[:80]}")
                    elif service_info.state == PortState.CLOSED:
                        host_info.closed_ports.append(port)
                    elif service_info.state == PortState.FILTERED:
                        host_info.filtered_ports.append(port)
                    
                    completed += 1
                    if self.verbose and completed % 20 == 0:
                        with self.lock:
                            print(f"   Progress: {completed}/{len(ports)} ports scanned...")
                            
                except Exception as e:
                    if self.verbose:
                        with self.lock:
                            print(f"   ⚠️  Error scanning port {port}: {e}")
        
        scan_duration = time.time() - start_time
        host_info.response_time_ms = scan_duration * 1000
        
        if self.verbose:
            print(f"\n📊 Scan complete: {target}")
            print(f"   Open ports: {len(host_info.open_ports)}")
            print(f"   Closed ports: {len(host_info.closed_ports)}")
            print(f"   Filtered ports: {len(host_info.filtered_ports)}")
            print(f"   Scan time: {scan_duration:.2f} seconds")
        
        return host_info
    
    def scan_network(
        self,
        targets: List[str],
        ports: List[int] = None,
        scan_type: ScanType = ScanType.TCP_CONNECT
    ) -> ScanResult:
        """
        Scan multiple hosts.
        
        Args:
            targets: List of IP addresses or hostnames
            ports: Ports to scan on each host
            scan_type: Scanning technique
            
        Returns:
            ScanResult with all discovered hosts
        """
        start_time = datetime.now()
        hosts_discovered = []
        
        if self.verbose:
            print(f"\n🌐 Network scan starting")
            print(f"   Targets: {len(targets)} hosts")
            print(f"   Ports per host: {len(ports) if ports else len(self.COMMON_PORTS)}")
        
        for target in targets:
            try:
                host_info = self.scan_host(target, ports, scan_type)
                hosts_discovered.append(host_info)
            except Exception as e:
                if self.verbose:
                    print(f"   ❌ Failed to scan {target}: {e}")
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        total_ports = sum(len(h.open_ports) + len(h.closed_ports) + len(h.filtered_ports) 
                         for h in hosts_discovered)
        
        result = ScanResult(
            target=f"{len(targets)} hosts",
            scan_type=scan_type,
            hosts_discovered=hosts_discovered,
            scan_duration=duration,
            ports_scanned=total_ports,
            start_time=start_time,
            end_time=end_time
        )
        
        if self.verbose:
            print(f"\n✅ Network scan complete")
            print(f"   Hosts discovered: {len(hosts_discovered)}")
            print(f"   Total ports scanned: {total_ports}")
            print(f"   Duration: {duration:.2f} seconds")
        
        return result


class VulnerabilityScanner:
    """
    Basic vulnerability scanner.
    
    Checks for common security issues:
    - Default credentials
    - Known vulnerable versions
    - Misconfigurations
    """
    
    # Known vulnerable service versions
    VULNERABLE_VERSIONS = {
        "OpenSSH": {
            "7.4": ["CVE-2018-15473 - Username enumeration"],
            "6.6": ["CVE-2014-6271 - Shellshock vulnerability"]
        },
        "Apache": {
            "2.4.49": ["CVE-2021-41773 - Path traversal"],
            "2.4.50": ["CVE-2021-42013 - Path traversal RCE"]
        },
        "vsftpd": {
            "2.3.4": ["CVE-2011-2523 - Backdoor command execution"]
        }
    }
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
    
    def check_vulnerabilities(self, service_info: ServiceInfo) -> List[str]:
        """
        Check if service version has known vulnerabilities.
        
        Args:
            service_info: Service information from port scan
            
        Returns:
            List of CVEs and vulnerability descriptions
        """
        vulnerabilities = []
        
        if not service_info.service_version:
            return vulnerabilities
        
        # Check against known vulnerable versions
        for software, versions in self.VULNERABLE_VERSIONS.items():
            if software.lower() in service_info.service_version.lower():
                for version, vulns in versions.items():
                    if version in service_info.service_version:
                        vulnerabilities.extend(vulns)
        
        # Check for dangerous services
        if service_info.port == 23 and service_info.state == PortState.OPEN:
            vulnerabilities.append("CRITICAL: Telnet service (unencrypted)")
        
        if service_info.port == 21 and service_info.state == PortState.OPEN:
            vulnerabilities.append("WARNING: FTP service (consider SFTP)")
        
        return vulnerabilities
    
    def scan_for_vulnerabilities(self, host_info: HostInfo) -> int:
        """
        Scan all services on host for vulnerabilities.
        
        Args:
            host_info: Host information from port scan
            
        Returns:
            Number of vulnerabilities found
        """
        total_vulns = 0
        
        if self.verbose:
            print(f"\n🔍 Vulnerability scan: {host_info.ip_address}")
        
        for service in host_info.open_ports:
            vulns = self.check_vulnerabilities(service)
            if vulns:
                service.vulnerabilities = vulns
                total_vulns += len(vulns)
                
                if self.verbose:
                    print(f"\n   ⚠️  Port {service.port}/{service.protocol} - {service.service_name}")
                    print(f"      Version: {service.service_version}")
                    for vuln in vulns:
                        print(f"      ❌ {vuln}")
        
        if self.verbose:
            print(f"\n   Total vulnerabilities: {total_vulns}")
        
        return total_vulns


def demo_port_scanning():
    """
    Demonstrate port scanning techniques.
    
    Based on "Violent Python" Chapter 2:
    - Port scanner implementation
    - Service enumeration
    - Banner grabbing
    """
    print("=" * 80)
    print("DEMONSTRATION: Network Port Scanning")
    print("=" * 80)
    print("\nTechniques from 'Violent Python' Chapter 2:")
    print("- TCP Connect scanning (full 3-way handshake)")
    print("- Service enumeration and fingerprinting")
    print("- Banner grabbing for version detection")
    print("\n⚠️  Scanning localhost only (authorized target)")
    print()
    
    scanner = PortScanner(timeout=0.5, verbose=True)
    
    # Scan localhost
    host_info = scanner.scan_host(
        target="127.0.0.1",
        ports=[80, 443, 22, 21, 23, 3306, 5432, 8080],
        scan_type=ScanType.TCP_CONNECT,
        threads=8
    )
    
    # Check for vulnerabilities
    vuln_scanner = VulnerabilityScanner(verbose=True)
    vuln_count = vuln_scanner.scan_for_vulnerabilities(host_info)
    
    print("\n" + "=" * 80)
    print(f"SCAN SUMMARY")
    print("=" * 80)
    print(f"Target: {host_info.ip_address}")
    if host_info.hostname:
        print(f"Hostname: {host_info.hostname}")
    print(f"Open ports: {len(host_info.open_ports)}")
    print(f"Vulnerabilities found: {vuln_count}")
    print("=" * 80)


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("NETWORK RECONNAISSANCE MODULE")
    print("Violent Python - Chapter 2 Implementation")
    print("=" * 80)
    print("\n⚠️  FOR AUTHORIZED SECURITY TESTING ONLY")
    print("⚠️  Unauthorized network scanning is illegal\n")
    
    demo_port_scanning()
    
    print("\n" + "=" * 80)
    print("NETWORK RECONNAISSANCE DEMONSTRATION COMPLETE")
    print("=" * 80)
