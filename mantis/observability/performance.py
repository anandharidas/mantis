"""Performance monitoring and profiling."""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
import time
import psutil
import threading
from collections import deque


@dataclass
class PerformanceSnapshot:
    """Performance metrics snapshot."""
    timestamp: datetime
    cpu_percent: float
    memory_mb: float
    memory_percent: float
    disk_io_read_mb: float
    disk_io_write_mb: float
    network_sent_mb: float
    network_recv_mb: float
    active_threads: int
    open_files: int


class PerformanceMonitor:
    """Monitor system performance metrics."""
    
    def __init__(self, history_size: int = 1000):
        """
        Initialize performance monitor.
        
        Args:
            history_size: Number of snapshots to keep in history
        """
        self.history_size = history_size
        self.snapshots: deque = deque(maxlen=history_size)
        self._lock = threading.Lock()
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._interval = 1.0  # seconds
        
        # Initial baseline
        self._baseline_io = self._get_io_stats()
        self._baseline_network = self._get_network_stats()
    
    def _get_io_stats(self) -> Dict[str, float]:
        """Get current I/O statistics."""
        try:
            io = psutil.disk_io_counters()
            if io:
                return {
                    "read_bytes": io.read_bytes,
                    "write_bytes": io.write_bytes,
                }
        except:
            pass
        return {"read_bytes": 0, "write_bytes": 0}
    
    def _get_network_stats(self) -> Dict[str, float]:
        """Get current network statistics."""
        try:
            net = psutil.net_io_counters()
            if net:
                return {
                    "bytes_sent": net.bytes_sent,
                    "bytes_recv": net.bytes_recv,
                }
        except:
            pass
        return {"bytes_sent": 0, "bytes_recv": 0}
    
    def take_snapshot(self) -> PerformanceSnapshot:
        """Take a performance snapshot."""
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=0.1)
            
            # Memory
            memory = psutil.virtual_memory()
            memory_mb = memory.used / (1024 ** 2)
            memory_percent = memory.percent
            
            # I/O (delta from baseline)
            current_io = self._get_io_stats()
            io_read_mb = (current_io["read_bytes"] - self._baseline_io["read_bytes"]) / (1024 ** 2)
            io_write_mb = (current_io["write_bytes"] - self._baseline_io["write_bytes"]) / (1024 ** 2)
            
            # Network (delta from baseline)
            current_net = self._get_network_stats()
            net_sent_mb = (current_net["bytes_sent"] - self._baseline_network["bytes_sent"]) / (1024 ** 2)
            net_recv_mb = (current_net["bytes_recv"] - self._baseline_network["bytes_recv"]) / (1024 ** 2)
            
            # Threads
            active_threads = threading.active_count()
            
            # Open files
            try:
                process = psutil.Process()
                open_files = len(process.open_files())
            except:
                open_files = 0
            
            snapshot = PerformanceSnapshot(
                timestamp=datetime.now(),
                cpu_percent=cpu_percent,
                memory_mb=memory_mb,
                memory_percent=memory_percent,
                disk_io_read_mb=io_read_mb,
                disk_io_write_mb=io_write_mb,
                network_sent_mb=net_sent_mb,
                network_recv_mb=net_recv_mb,
                active_threads=active_threads,
                open_files=open_files,
            )
            
            with self._lock:
                self.snapshots.append(snapshot)
            
            return snapshot
            
        except Exception as e:
            # Return minimal snapshot on error
            return PerformanceSnapshot(
                timestamp=datetime.now(),
                cpu_percent=0.0,
                memory_mb=0.0,
                memory_percent=0.0,
                disk_io_read_mb=0.0,
                disk_io_write_mb=0.0,
                network_sent_mb=0.0,
                network_recv_mb=0.0,
                active_threads=0,
                open_files=0,
            )
    
    def start_monitoring(self, interval: float = 1.0):
        """
        Start continuous monitoring.
        
        Args:
            interval: Snapshot interval in seconds
        """
        if self._monitoring:
            return
        
        self._interval = interval
        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop continuous monitoring."""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
    
    def _monitor_loop(self):
        """Monitoring loop."""
        while self._monitoring:
            self.take_snapshot()
            time.sleep(self._interval)
    
    def get_current_stats(self) -> Dict[str, Any]:
        """Get current performance statistics."""
        if not self.snapshots:
            return {}
        
        latest = self.snapshots[-1]
        return {
            "cpu_percent": latest.cpu_percent,
            "memory_mb": latest.memory_mb,
            "memory_percent": latest.memory_percent,
            "disk_io_read_mb": latest.disk_io_read_mb,
            "disk_io_write_mb": latest.disk_io_write_mb,
            "network_sent_mb": latest.network_sent_mb,
            "network_recv_mb": latest.network_recv_mb,
            "active_threads": latest.active_threads,
            "open_files": latest.open_files,
            "timestamp": latest.timestamp.isoformat(),
        }
    
    def get_average_stats(self, window_seconds: Optional[float] = None) -> Dict[str, float]:
        """
        Get average statistics over a time window.
        
        Args:
            window_seconds: Time window in seconds (None = all history)
        
        Returns:
            Dictionary of average statistics
        """
        if not self.snapshots:
            return {}
        
        with self._lock:
            if window_seconds:
                cutoff_time = datetime.now().timestamp() - window_seconds
                relevant_snapshots = [
                    s for s in self.snapshots
                    if s.timestamp.timestamp() >= cutoff_time
                ]
            else:
                relevant_snapshots = list(self.snapshots)
        
        if not relevant_snapshots:
            return {}
        
        n = len(relevant_snapshots)
        return {
            "cpu_percent": sum(s.cpu_percent for s in relevant_snapshots) / n,
            "memory_mb": sum(s.memory_mb for s in relevant_snapshots) / n,
            "memory_percent": sum(s.memory_percent for s in relevant_snapshots) / n,
            "active_threads": sum(s.active_threads for s in relevant_snapshots) / n,
        }
    
    def get_history(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get performance history.
        
        Args:
            limit: Maximum number of snapshots to return
        
        Returns:
            List of snapshot dictionaries
        """
        with self._lock:
            snapshots = list(self.snapshots)
            if limit:
                snapshots = snapshots[-limit:]
        
        return [
            {
                "timestamp": s.timestamp.isoformat(),
                "cpu_percent": s.cpu_percent,
                "memory_mb": s.memory_mb,
                "memory_percent": s.memory_percent,
                "disk_io_read_mb": s.disk_io_read_mb,
                "disk_io_write_mb": s.disk_io_write_mb,
                "network_sent_mb": s.network_sent_mb,
                "network_recv_mb": s.network_recv_mb,
                "active_threads": s.active_threads,
                "open_files": s.open_files,
            }
            for s in snapshots
        ]

