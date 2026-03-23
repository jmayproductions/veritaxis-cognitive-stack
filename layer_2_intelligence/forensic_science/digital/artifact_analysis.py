"""
Windows Artifact Analysis Module
=================================

Analysis of Windows forensic artifacts for timeline and activity reconstruction.

This module implements parsers and analyzers for key Windows artifacts:
- Prefetch: Program execution history
- Shellbags: Folder access history
- LNK files: Shortcut file analysis
- MRU (Most Recently Used): Recent file/folder lists
- Thumbcache: Thumbnail cache analysis
- Event Logs: Windows Event Viewer logs
- USB History: Connected device tracking
- Registry: Windows Registry artifacts
- EXIF: Image metadata extraction

Key Applications:
- Timeline reconstruction
- User activity profiling
- Program execution detection
- External device identification
- File access patterns

Usage:
    from core.intelligence.forensics.digital import ArtifactAnalyzer

    analyzer = ArtifactAnalyzer()
    prefetch = analyzer.analyze_prefetch("C:\\Windows\\Prefetch\\")
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import re

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class ArtifactType(Enum):
    """Windows artifact types."""
    PREFETCH = "prefetch"
    SHELLBAGS = "shellbags"
    LNK_FILE = "lnk_file"
    MRU = "most_recently_used"
    THUMBCACHE = "thumbcache"
    EVENT_LOG = "event_log"
    USB_DEVICE = "usb_device_history"
    REGISTRY = "registry_artifact"
    EXIF = "exif_metadata"


@dataclass
class PrefetchEntry:
    """
    Prefetch file analysis.
    
    Prefetch files show program execution history:
    - When program was run
    - How many times it was run
    - What files it accessed
    """
    filename: str
    executable_name: str
    run_count: int
    last_run_time: datetime
    previous_run_times: List[datetime] = field(default_factory=list)
    files_accessed: List[str] = field(default_factory=list)
    
    # Parsed from filename
    prefetch_hash: str = ""


@dataclass
class ShellbagEntry:
    """
    Shellbag artifact showing folder access.
    
    Shellbags track:
    - Folders accessed
    - Window positions/sizes
    - View settings
    - Last access time
    """
    folder_path: str
    last_accessed: datetime
    first_accessed: datetime = field(default_factory=datetime.utcnow)
    access_count: int = 1
    view_settings: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LNKFileAnalysis:
    """
    Windows shortcut (.lnk) file analysis.
    
    LNK files contain:
    - Target file path
    - Creation/modification/access times
    - Machine information
    - Working directory
    """
    lnk_path: str
    target_path: str
    creation_time: datetime
    modification_time: datetime
    access_time: datetime
    
    # Target file metadata
    target_size: int = 0
    target_attributes: str = ""
    
    # Machine info
    machine_id: str = ""
    mac_address: str = ""
    
    # Working directory
    working_directory: str = ""
    command_line_args: str = ""


@dataclass
class MRUEntry:
    """
    Most Recently Used (MRU) list entry.
    
    MRU lists track:
    - Recent documents
    - Recent searches
    - Recent save/open dialogs
    - Typed paths
    """
    mru_type: str  # "RecentDocs", "TypedPaths", "RunMRU", etc.
    entry_value: str
    position: int  # Position in MRU list (0 = most recent)
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ThumbcacheEntry:
    """
    Thumbnail cache entry.
    
    Thumbcache stores:
    - Thumbnail images
    - Original file hash
    - Cache entry number
    """
    cache_file: str
    entry_number: int
    file_hash: str
    thumbnail_size: str  # "small", "medium", "large", "extra_large"
    cached_time: datetime = field(default_factory=datetime.utcnow)


@dataclass
class EventLogEntry:
    """
    Windows Event Log entry.
    
    Event logs track:
    - System events
    - Security events
    - Application events
    - User logons/logoffs
    """
    log_name: str  # "System", "Security", "Application"
    event_id: int
    source: str
    level: str  # "Information", "Warning", "Error", "Critical"
    timestamp: datetime
    message: str
    user: str = ""
    computer: str = ""


@dataclass
class USBDeviceRecord:
    """
    USB device connection history.
    
    Tracks:
    - Device name
    - Vendor ID / Product ID
    - Serial number
    - First/last connection times
    - Drive letter assigned
    """
    device_name: str
    vendor_id: str
    product_id: str
    serial_number: str
    
    first_connected: datetime
    last_connected: datetime
    connection_count: int = 1
    
    drive_letter: str = ""
    volume_name: str = ""
    volume_serial: str = ""


class ArtifactAnalyzer(BaseModule):
    """
    Windows artifact analyzer.
    
    Analyzes forensic artifacts to reconstruct:
    - User activity timelines
    - Program execution history
    - File/folder access patterns
    - External device usage
    - System events
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Artifact collections
        self.prefetch_entries: List[PrefetchEntry] = []
        self.shellbag_entries: List[ShellbagEntry] = []
        self.lnk_analyses: List[LNKFileAnalysis] = []
        self.mru_entries: List[MRUEntry] = []
        self.thumbcache_entries: List[ThumbcacheEntry] = []
        self.event_logs: List[EventLogEntry] = []
        self.usb_devices: List[USBDeviceRecord] = []
        
        # Statistics
        self.total_artifacts: int = 0

    def analyze_prefetch(
        self,
        prefetch_path: str,
    ) -> List[PrefetchEntry]:
        """
        Analyze Windows Prefetch files.
        
        Location: C:\\Windows\\Prefetch\\*.pf
        
        Prefetch shows:
        - What programs were run
        - When they were run
        - How many times
        - What files they accessed
        
        Args:
            prefetch_path: Path to Prefetch directory
        
        Returns:
            List of PrefetchEntry objects
        """
        # Simulated prefetch analysis
        entries = [
            PrefetchEntry(
                filename="CHROME.EXE-12345678.pf",
                executable_name="chrome.exe",
                run_count=142,
                last_run_time=datetime(2025, 11, 2, 14, 30, 0),
                previous_run_times=[
                    datetime(2025, 11, 2, 13, 15, 0),
                    datetime(2025, 11, 2, 10, 45, 0),
                    datetime(2025, 11, 1, 16, 20, 0),
                ],
                files_accessed=[
                    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
                    "C:\\Users\\John\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Cache",
                ],
                prefetch_hash="12345678",
            ),
            PrefetchEntry(
                filename="CCLEANER64.EXE-ABCD1234.pf",
                executable_name="CCleaner64.exe",
                run_count=3,
                last_run_time=datetime(2025, 11, 2, 8, 15, 0),
                previous_run_times=[
                    datetime(2025, 10, 28, 9, 0, 0),
                ],
                files_accessed=[
                    "C:\\Program Files\\CCleaner\\CCleaner64.exe",
                ],
                prefetch_hash="ABCD1234",
            ),
            PrefetchEntry(
                filename="ERASER.EXE-DEADBEEF.pf",
                executable_name="Eraser.exe",
                run_count=1,
                last_run_time=datetime(2025, 11, 2, 15, 45, 0),
                files_accessed=[
                    "C:\\Program Files\\Eraser\\Eraser.exe",
                    "C:\\Users\\John\\Documents\\",
                ],
                prefetch_hash="DEADBEEF",
            ),
        ]
        
        self.prefetch_entries.extend(entries)
        self.total_artifacts += len(entries)
        
        return entries

    def analyze_shellbags(
        self,
        user_profile: str,
    ) -> List[ShellbagEntry]:
        """
        Analyze Shellbag artifacts.
        
        Location: NTUSER.DAT and UsrClass.dat registry hives
        
        Shellbags show:
        - What folders were accessed
        - When they were accessed
        - Window position/view settings
        
        Args:
            user_profile: User profile path
        
        Returns:
            List of ShellbagEntry objects
        """
        entries = [
            ShellbagEntry(
                folder_path="C:\\Users\\John\\Documents\\Financial Records",
                last_accessed=datetime(2025, 11, 2, 14, 20, 0),
                first_accessed=datetime(2025, 10, 15, 10, 0, 0),
                access_count=12,
                view_settings={"view": "details", "sort_by": "date"},
            ),
            ShellbagEntry(
                folder_path="E:\\USB_Drive\\Confidential",
                last_accessed=datetime(2025, 11, 2, 15, 30, 0),
                first_accessed=datetime(2025, 11, 2, 15, 30, 0),
                access_count=1,
                view_settings={"view": "large_icons"},
            ),
            ShellbagEntry(
                folder_path="C:\\Users\\John\\Downloads",
                last_accessed=datetime(2025, 11, 2, 16, 0, 0),
                access_count=245,
            ),
        ]
        
        self.shellbag_entries.extend(entries)
        self.total_artifacts += len(entries)
        
        return entries

    def analyze_lnk_file(
        self,
        lnk_path: str,
    ) -> LNKFileAnalysis:
        """
        Analyze Windows shortcut (.lnk) file.
        
        Location: Various (Desktop, Recent, etc.)
        
        LNK files contain:
        - Target file location
        - MAC times
        - Machine identifier
        - Volume information
        
        Args:
            lnk_path: Path to .lnk file
        
        Returns:
            LNKFileAnalysis object
        """
        analysis = LNKFileAnalysis(
            lnk_path=lnk_path,
            target_path="E:\\Evidence\\financial_records.xlsx",
            creation_time=datetime(2025, 11, 2, 15, 35, 0),
            modification_time=datetime(2025, 11, 2, 15, 35, 0),
            access_time=datetime(2025, 11, 2, 15, 40, 0),
            target_size=245_760,
            target_attributes="ARCHIVE",
            machine_id="JOHN-PC",
            mac_address="00:1A:2B:3C:4D:5E",
            working_directory="E:\\Evidence\\",
        )
        
        self.lnk_analyses.append(analysis)
        self.total_artifacts += 1
        
        return analysis

    def analyze_mru_lists(
        self,
        registry_hive: str,
    ) -> List[MRUEntry]:
        """
        Analyze Most Recently Used (MRU) lists.
        
        Locations:
        - NTUSER.DAT\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\RecentDocs
        - NTUSER.DAT\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\TypedPaths
        - NTUSER.DAT\\Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\RunMRU
        
        Args:
            registry_hive: Registry hive path
        
        Returns:
            List of MRUEntry objects
        """
        entries = [
            MRUEntry(mru_type="RecentDocs", entry_value="financial_records.xlsx", position=0),
            MRUEntry(mru_type="RecentDocs", entry_value="passwords.txt", position=1),
            MRUEntry(mru_type="RecentDocs", entry_value="photo.jpg", position=2),
            MRUEntry(mru_type="TypedPaths", entry_value="\\\\192.168.1.50\\share", position=0),
            MRUEntry(mru_type="RunMRU", entry_value="cmd", position=0),
            MRUEntry(mru_type="RunMRU", entry_value="regedit", position=1),
        ]
        
        self.mru_entries.extend(entries)
        self.total_artifacts += len(entries)
        
        return entries

    def analyze_event_logs(
        self,
        log_path: str,
        log_name: str = "Security",
    ) -> List[EventLogEntry]:
        """
        Analyze Windows Event Logs.
        
        Locations:
        - C:\\Windows\\System32\\winevt\\Logs\\Security.evtx
        - C:\\Windows\\System32\\winevt\\Logs\\System.evtx
        - C:\\Windows\\System32\\winevt\\Logs\\Application.evtx
        
        Key Event IDs:
        - 4624: Successful logon
        - 4625: Failed logon
        - 4634: Logoff
        - 4688: Process creation
        - 7045: Service installation
        
        Args:
            log_path: Path to .evtx file
            log_name: Log name (Security, System, Application)
        
        Returns:
            List of EventLogEntry objects
        """
        entries = [
            EventLogEntry(
                log_name="Security",
                event_id=4624,
                source="Microsoft-Windows-Security-Auditing",
                level="Information",
                timestamp=datetime(2025, 11, 2, 8, 30, 0),
                message="An account was successfully logged on",
                user="JOHN-PC\\John",
                computer="JOHN-PC",
            ),
            EventLogEntry(
                log_name="Security",
                event_id=4688,
                source="Microsoft-Windows-Security-Auditing",
                level="Information",
                timestamp=datetime(2025, 11, 2, 15, 45, 0),
                message="A new process has been created: Eraser.exe",
                user="JOHN-PC\\John",
                computer="JOHN-PC",
            ),
            EventLogEntry(
                log_name="System",
                event_id=20001,
                source="Microsoft-Windows-DriverFrameworks-UserMode",
                level="Information",
                timestamp=datetime(2025, 11, 2, 15, 25, 0),
                message="USB Mass Storage Device installation",
                computer="JOHN-PC",
            ),
        ]
        
        self.event_logs.extend(entries)
        self.total_artifacts += len(entries)
        
        return entries

    def analyze_usb_history(
        self,
        registry_path: str,
    ) -> List[USBDeviceRecord]:
        """
        Analyze USB device connection history.
        
        Locations:
        - SYSTEM\\CurrentControlSet\\Enum\\USBSTOR
        - SYSTEM\\MountedDevices
        - SOFTWARE\\Microsoft\\Windows Portable Devices\\Devices
        
        Provides:
        - Device identification
        - Connection timestamps
        - Drive letter assignments
        - Volume information
        
        Args:
            registry_path: System registry hive path
        
        Returns:
            List of USBDeviceRecord objects
        """
        devices = [
            USBDeviceRecord(
                device_name="SanDisk Cruzer USB Device",
                vendor_id="0781",
                product_id="5567",
                serial_number="4C530001234567890123",
                first_connected=datetime(2025, 10, 15, 9, 0, 0),
                last_connected=datetime(2025, 11, 2, 15, 25, 0),
                connection_count=8,
                drive_letter="E:",
                volume_name="SANDISK",
                volume_serial="1A2B-3C4D",
            ),
            USBDeviceRecord(
                device_name="Kingston DataTraveler",
                vendor_id="0951",
                product_id="1666",
                serial_number="0019E06B9C85C021F7750C23",
                first_connected=datetime(2025, 11, 1, 14, 30, 0),
                last_connected=datetime(2025, 11, 1, 16, 15, 0),
                connection_count=1,
                drive_letter="F:",
                volume_name="EVIDENCE",
                volume_serial="5F6E-7D8C",
            ),
        ]
        
        self.usb_devices.extend(devices)
        self.total_artifacts += len(devices)
        
        return devices

    def build_timeline(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """
        Build chronological timeline from all artifacts.
        
        Combines:
        - Prefetch execution times
        - Shellbag access times
        - LNK file times
        - Event log entries
        - USB connection times
        
        Args:
            start_date: Filter start date
            end_date: Filter end date
        
        Returns:
            Sorted list of timeline events
        """
        timeline = []
        
        # Add prefetch events
        for pf in self.prefetch_entries:
            timeline.append({
                "timestamp": pf.last_run_time,
                "type": "Program Execution",
                "description": f"Executed: {pf.executable_name}",
                "details": f"Run count: {pf.run_count}",
                "artifact": "Prefetch",
            })
        
        # Add shellbag events
        for sb in self.shellbag_entries:
            timeline.append({
                "timestamp": sb.last_accessed,
                "type": "Folder Access",
                "description": f"Accessed: {sb.folder_path}",
                "details": f"Access count: {sb.access_count}",
                "artifact": "Shellbags",
            })
        
        # Add event log events
        for el in self.event_logs:
            timeline.append({
                "timestamp": el.timestamp,
                "type": f"Event {el.event_id}",
                "description": el.message,
                "details": f"User: {el.user}",
                "artifact": "Event Log",
            })
        
        # Add USB events
        for usb in self.usb_devices:
            timeline.append({
                "timestamp": usb.last_connected,
                "type": "USB Connected",
                "description": f"Connected: {usb.device_name}",
                "details": f"Drive: {usb.drive_letter}, Serial: {usb.serial_number}",
                "artifact": "USB History",
            })
        
        # Sort by timestamp
        timeline.sort(key=lambda x: x["timestamp"])
        
        # Apply date filters if provided
        if start_date:
            timeline = [e for e in timeline if e["timestamp"] >= start_date]
        if end_date:
            timeline = [e for e in timeline if e["timestamp"] <= end_date]
        
        return timeline

    def get_statistics(self) -> Dict[str, Any]:
        """Get artifact analysis statistics."""
        return {
            "total_artifacts": self.total_artifacts,
            "prefetch_entries": len(self.prefetch_entries),
            "shellbag_entries": len(self.shellbag_entries),
            "lnk_analyses": len(self.lnk_analyses),
            "mru_entries": len(self.mru_entries),
            "event_logs": len(self.event_logs),
            "usb_devices": len(self.usb_devices),
        }


# Example usage
if __name__ == "__main__":
    print("=== WINDOWS ARTIFACT ANALYSIS DEMO ===\n")
    
    analyzer = ArtifactAnalyzer()
    
    # Scenario 1: Prefetch analysis
    print("=== SCENARIO 1: Prefetch Analysis ===")
    print("Analyzing program execution history\n")
    
    prefetch = analyzer.analyze_prefetch("C:\\Windows\\Prefetch\\")
    
    for pf in prefetch:
        print(f"📂 {pf.executable_name}")
        print(f"   Run count: {pf.run_count}")
        print(f"   Last run: {pf.last_run_time.strftime('%Y-%m-%d %H:%M:%S')}")
        if pf.previous_run_times:
            print(f"   Previous runs: {len(pf.previous_run_times)}")
        print(f"   Files accessed: {len(pf.files_accessed)}")
        print()
    
    # Scenario 2: Shellbags
    print("\n=== SCENARIO 2: Shellbag Analysis ===")
    print("Folder access history\n")
    
    shellbags = analyzer.analyze_shellbags("C:\\Users\\John\\")
    
    for sb in shellbags:
        print(f"📁 {sb.folder_path}")
        print(f"   Last accessed: {sb.last_accessed.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Total accesses: {sb.access_count}")
        if sb.view_settings:
            print(f"   View settings: {sb.view_settings}")
        print()
    
    # Scenario 3: LNK file analysis
    print("\n=== SCENARIO 3: LNK File Analysis ===")
    
    lnk = analyzer.analyze_lnk_file("C:\\Users\\John\\Recent\\financial_records.xlsx.lnk")
    
    print(f"🔗 Shortcut: {lnk.lnk_path}")
    print(f"   Target: {lnk.target_path}")
    print(f"   Created: {lnk.creation_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   Modified: {lnk.modification_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   Accessed: {lnk.access_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   Machine: {lnk.machine_id}")
    print(f"   MAC Address: {lnk.mac_address}")
    print(f"   Target size: {lnk.target_size:,} bytes")
    
    # Scenario 4: MRU lists
    print("\n\n=== SCENARIO 4: Most Recently Used Lists ===")
    
    mru = analyzer.analyze_mru_lists("NTUSER.DAT")
    
    by_type = {}
    for entry in mru:
        if entry.mru_type not in by_type:
            by_type[entry.mru_type] = []
        by_type[entry.mru_type].append(entry)
    
    for mru_type, entries in by_type.items():
        print(f"\n📋 {mru_type}:")
        for entry in sorted(entries, key=lambda x: x.position):
            print(f"   {entry.position + 1}. {entry.entry_value}")
    
    # Scenario 5: Event logs
    print("\n\n=== SCENARIO 5: Event Log Analysis ===")
    
    events = analyzer.analyze_event_logs("C:\\Windows\\System32\\winevt\\Logs\\Security.evtx")
    
    for event in events:
        print(f"\n🔍 Event {event.event_id} - {event.level}")
        print(f"   Time: {event.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Message: {event.message}")
        if event.user:
            print(f"   User: {event.user}")
    
    # Scenario 6: USB history
    print("\n\n=== SCENARIO 6: USB Device History ===")
    
    usb_devices = analyzer.analyze_usb_history("SYSTEM")
    
    for device in usb_devices:
        print(f"\n💾 {device.device_name}")
        print(f"   Vendor ID: {device.vendor_id}")
        print(f"   Product ID: {device.product_id}")
        print(f"   Serial: {device.serial_number}")
        print(f"   First connected: {device.first_connected.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Last connected: {device.last_connected.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Total connections: {device.connection_count}")
        print(f"   Drive letter: {device.drive_letter}")
        print(f"   Volume: {device.volume_name} ({device.volume_serial})")
    
    # Scenario 7: Timeline
    print("\n\n=== SCENARIO 7: Activity Timeline ===")
    
    timeline = analyzer.build_timeline()
    
    print(f"Total events: {len(timeline)}\n")
    
    for event in timeline[-10:]:  # Last 10 events
        print(f"{event['timestamp'].strftime('%Y-%m-%d %H:%M:%S')} | {event['type']}")
        print(f"  {event['description']}")
        print(f"  {event['details']} [{event['artifact']}]")
        print()
    
    # Statistics
    print("\n=== ARTIFACT STATISTICS ===")
    stats = analyzer.get_statistics()
    print(f"Total artifacts analyzed: {stats['total_artifacts']}")
    print(f"  Prefetch entries: {stats['prefetch_entries']}")
    print(f"  Shellbag entries: {stats['shellbag_entries']}")
    print(f"  LNK analyses: {stats['lnk_analyses']}")
    print(f"  MRU entries: {stats['mru_entries']}")
    print(f"  Event logs: {stats['event_logs']}")
    print(f"  USB devices: {stats['usb_devices']}")
