#!/usr/bin/env python3
# FACELESS TECH - SYSTEM CONTROLLER
# COORDINATES ALL BANNING COMPONENTS

import asyncio
import time
import json
import psutil
from datetime import datetime
from typing import Dict, List
from dataclasses import dataclass

@dataclass
class SystemMetrics:
    cpu_percent: float
    memory_percent: float
    network_io: Dict
    active_threads: int
    uptime: float

class WhatsAppBanSystem:
    def __init__(self):
        self.start_time = time.time()
        self.components = {}
        self.system_logs = []
        self.performance_metrics = []
        self.max_log_size = 1000
        
        # Initialize subsystems
        from Ban import ban_engine
        from MassReport import report_generator
        
        self.components = {
            'ban_engine': ban_engine,
            'report_generator': report_generator,
            # Other components will be added dynamically
        }
        
        self.log_event("SYSTEM_INITIALIZED", "WhatsApp Ban System started")
    
    def log_event(self, event_type: str, message: str, level: str = "INFO"):
        """Log system event"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'message': message,
            'level': level,
            'component': 'SYSTEM_CONTROLLER'
        }
        
        self.system_logs.append(log_entry)
        
        # Trim logs if too large
        if len(self.system_logs) > self.max_log_size:
            self.system_logs = self.system_logs[-self.max_log_size:]
        
        # Print to console (for terminal dashboard)
        print(f"[{log_entry['timestamp'].split('T')[1][:8]}] [{level}] {message}")
        
        return log_entry
    
    async def initialize_subsystems(self):
        """Initialize all subsystems"""
        try:
            # Start Ban Engine session
            await self.components['ban_engine'].start_session()
            self.log_event("SUBSYSTEM_INIT", "Ban Engine initialized")
            
            # Initialize other components
            self.components['report_generator'].active = False
            self.log_event("SUBSYSTEM_INIT", "Report Generator initialized")
            
            # Load configuration
            self._load_config()
            
            self.log_event("SYSTEM_READY", "All subsystems initialized successfully")
            return True
            
        except Exception as e:
            self.log_event("INIT_FAILED", f"Subsystem initialization failed: {str(e)}", "ERROR")
            return False
    
    def _load_config(self):
        """Load system configuration"""
        default_config = {
            'max_concurrent_bans': 3,
            'report_intensity': 'extreme',
            'proxy_rotation': True,
            'auto_save_history': True,
            'log_level': 'DEBUG',
            'rate_limit_bypass': True,
            'stealth_mode': False
        }
        
        try:
            with open('system_config.json', 'r') as f:
                loaded_config = json.load(f)
                default_config.update(loaded_config)
        except:
            # Save default config
            with open('system_config.json', 'w') as f:
                json.dump(default_config, f, indent=2)
        
        self.config = default_config
    
    def get_system_status(self) -> Dict:
        """Get comprehensive system status"""
        metrics = self.collect_metrics()
        
        status = {
            'overall_status': 'OPERATIONAL',
            'uptime': time.time() - self.start_time,
            'metrics': metrics._asdict() if hasattr(metrics, '_asdict') else vars(metrics),
            'components': {},
            'active_operations': 0,
            'last_error': None,
            'performance_score': self._calculate_performance_score()
        }
        
        # Check component status
        for name, component in self.components.items():
            try:
                if hasattr(component, 'get_system_stats'):
                    stats = component.get_system_stats()
                    status['components'][name] = {
                        'status': 'ONLINE',
                        'stats': stats
                    }
                else:
                    status['components'][name] = {'status': 'UNKNOWN'}
                    
                # Count active operations
                if name == 'ban_engine' and hasattr(component, 'active_bans'):
                    status['active_operations'] += len([
                        b for b in component.active_bans.values() 
                        if b['status'] not in ['COMPLETED', 'STOPPED', 'FAILED']
                    ])
                    
            except Exception as e:
                status['components'][name] = {
                    'status': 'ERROR',
                    'error': str(e)
                }
                status['last_error'] = str(e)
        
        return status
    
    def collect_metrics(self) -> SystemMetrics:
        """Collect system performance metrics"""
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory_percent = psutil.virtual_memory().percent
        
        net_io = psutil.net_io_counters()
        network_io = {
            'bytes_sent': net_io.bytes_sent,
            'bytes_recv': net_io.bytes_recv,
            'packets_sent': net_io.packets_sent,
            'packets_recv': net_io.packets_recv
        }
        
        return SystemMetrics(
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            network_io=network_io,
            active_threads=len(psutil.Process().threads()),
            uptime=time.time() - self.start_time
        )
    
    def _calculate_performance_score(self) -> float:
        """Calculate system performance score (0-100)"""
        metrics = self.collect_metrics()
        
        # CPU score (lower is better)
        cpu_score = max(0, 100 - metrics.cpu_percent)
        
        # Memory score (lower usage is better)
        mem_score = max(0, 100 - metrics.memory_percent * 0.8)
        
        # Activity score based on operations
        activity_score = min(100, len([
            b for b in self.components.get('ban_engine', {}).get('active_bans', {}).values()
            if b.get('status') not in ['COMPLETED', 'STOPPED', 'FAILED']
        ]) * 10)
        
        # Overall score (weighted average)
        total_score = (cpu_score * 0.3) + (mem_score * 0.3) + (activity_score * 0.4)
        
        # Store in metrics history
        self.performance_metrics.append({
            'timestamp': datetime.now().isoformat(),
            'score': total_score,
            'cpu_percent': metrics.cpu_percent,
            'memory_percent': metrics.memory_percent
        })
        
        # Trim history
        if len(self.performance_metrics) > 100:
            self.performance_metrics = self.performance_metrics[-100:]
        
        return round(total_score, 1)
    
    def get_system_logs(self, limit: int = 50) -> List[Dict]:
        """Get recent system logs"""
        return self.system_logs[-limit:] if self.system_logs else []
    
    def clear_logs(self):
        """Clear system logs"""
        self.system_logs.clear()
        self.log_event("LOGS_CLEARED", "System logs cleared by user")
    
    def emergency_stop(self):
        """Emergency stop all operations"""
        self.log_event("EMERGENCY_STOP", "All operations halted", "CRITICAL")
        
        # Stop all components
        for name, component in self.components.items():
            try:
                if hasattr(component, 'stop_generation'):
                    component.stop_generation()
                if hasattr(component, 'stop_ban'):
                    # Stop all active bans
                    for ban_id in list(getattr(component, 'active_bans', {}).keys()):
                        component.stop_ban(ban_id)
            except Exception as e:
                self.log_event(f"STOP_ERROR_{name}", str(e), "ERROR")
        
        return {"status": "ALL_OPERATIONS_STOPPED", "timestamp": datetime.now().isoformat()}
    
    def save_system_state(self):
        """Save current system state"""
        state = {
            'system_logs': self.system_logs[-100:],
            'performance_metrics': self.performance_metrics[-50:],
            'components_state': {},
            'saved_at': datetime.now().isoformat(),
            'uptime': time.time() - self.start_time
        }
        
        try:
            with open('system_state.json', 'w') as f:
                json.dump(state, f, indent=2)
            
            self.log_event("STATE_SAVED", "System state saved to disk")
            return True
            
        except Exception as e:
            self.log_event("STATE_SAVE_FAILED", str(e), "ERROR")
            return False
    
    def load_system_state(self):
        """Load saved system state
