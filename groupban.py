#!/usr/bin/env python3
# FACELESS TECH - MAIN GROUP BAN APPLICATION
# ULTIMATE WHATSAPP GROUP DESTRUCTION

import asyncio
import json
import time
import sys
import signal
from datetime import datetime
from typing import Dict, Optional
from colorama import init, Fore, Style

# Initialize colorama for terminal colors
init(autoreset=True)

# Import system components
from Ban import WhatsAppBanEngine
from MassReport import MassReportGenerator
from System import WhatsAppBanSystem
from Exploits import ExploitEngine
from protocol import ProtocolMonitor

class WhatsAppGroupBan:
    def __init__(self):
        self.system = WhatsAppBanSystem()
        self.ban_engine = WhatsAppBanEngine()
        self.report_generator = MassReportGenerator()
        self.exploit_engine = ExploitEngine()
        self.protocol_monitor = ProtocolMonitor()
        
        self.running = True
        self.current_operation = None
        
        # Register signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.shutdown)
        signal.signal(signal.SIGTERM, self.shutdown)
    
    async def initialize(self):
        """Initialize the complete system"""
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.YELLOW}⚔️ FACELESS TECH - WHATSAPP GROUP BAN SYSTEM")
        print(f"{Fore.CYAN}{'='*60}")
        
        print(f"{Fore.GREEN}[+] Initializing subsystems...")
        
        # Initialize system controller
        await self.system.initialize_subsystems()
        
        # Start protocol monitor
        await self.protocol_monitor.start_monitoring()
        
        # Initialize exploit engine
        await self.exploit_engine.initialize()
        
        print(f"{Fore.GREEN}[✓] System initialized successfully")
        print(f"{Fore.CYAN}{'-'*60}")
        
        return True
    
    async def parse_group_link(self, link: str) -> Dict:
        """Parse WhatsApp group link"""
        try:
            group_info = await self.ban_engine.parse_group_link(link)
            
            print(f"{Fore.GREEN}[+] Link parsed successfully")
            print(f"{Fore.CYAN}   Invite Code: {Fore.WHITE}{group_info['invite_code']}")
            print(f"{Fore.CYAN}   Group ID: {Fore.WHITE}{group_info['group_id']}")
            
            return group_info
            
        except Exception as e:
            print(f"{Fore.RED}[✗] Error parsing link: {e}")
            raise
    
    async def start_ban_operation(self, group_link: str, intensity: str = "extreme"):
        """Start complete ban operation"""
        try:
            print(f"\n{Fore.YELLOW}{'='*60}")
            print(f"{Fore.RED}🚨 INITIATING GROUP BAN OPERATION")
            print(f"{Fore.YELLOW}{'='*60}")
            
            # Parse group link
            group_info = await self.parse_group_link(group_link)
            
            # Update current operation
            self.current_operation = {
                'group_info': group_info,
                'start_time': datetime.now().isoformat(),
                'intensity': intensity,
                'status': 'starting'
            }
            
            # Log operation start
            self.system.log_event("BAN_OPERATION_START", 
                                 f"Starting ban on group {group_info['invite_code']}", 
                                 "WARNING")
            
            # Step 1: Initiate ban engine
            print(f"{Fore.CYAN}[1] Initializing ban engine...")
            ban_result = await self.ban_engine.initiate_ban(group_info, intensity)
            
            print(f"{Fore.GREEN}[✓] Ban ID: {ban_result['ban_id']}")
            print(f"{Fore.CYAN}   Status: {ban_result['status']}")
            
            # Step 2: Start mass reporting
            print(f"{Fore.CYAN}[2] Starting mass report generation...")
            
            report_count = 100 if intensity == "extreme" else 50 if intensity == "high" else 25
            
            report_task = asyncio.create_task(
                self.report_generator.generate_report_storm(group_info, report_count)
            )
            
            # Step 3: Start protocol exploitation
            print(f"{Fore.CYAN}[3] Starting protocol exploitation...")
            exploit_task = asyncio.create_task(
                self.exploit_engine.execute_exploits(group_info)
            )
            
            # Step 4: Monitor progress
            print(f"{Fore.CYAN}[4] Starting real-time monitoring...")
            await self.monitor_operation(ban_result['ban_id'], report_task, exploit_task)
            
            return ban_result
            
        except Exception as e:
            print(f"{Fore.RED}[✗] Operation failed: {e}")
            self.system.log_event("OPERATION_FAILED", str(e), "ERROR")
            raise
    
    async def monitor_operation(self, ban_id: str, report_task, exploit_task):
        """Monitor ban operation progress"""
        start_time = time.time()
        
        print(f"\n{Fore.CYAN}[📊] REAL-TIME OPERATION MONITOR")
        print(f"{Fore.CYAN}{'-'*40}")
        
        while True:
            try:
                # Get current status from all components
                ban_status = self.ban_engine.get_ban_status(ban_id)
                report_stats = self.report_generator.get_report_stats()
                system_status = self.system.get_system_status()
                
                # Clear line and update status
                sys.stdout.write('\033[F' * 8)  # Move cursor up 8 lines
                
                # Display status dashboard
                print(f"{Fore.CYAN}{'='*40}")
                print(f"{Fore.YELLOW}⚡ OPERATION STATUS")
                print(f"{Fore.CYAN}{'-'*40}")
                
                # Ban Engine Status
                print(f"{Fore.WHITE}Ban Engine: {Fore.GREEN if ban_status['status'] != 'FAILED' else Fore.RED}{ban_status['status']}")
                print(f"{Fore.WHITE}Reports Sent: {Fore.CYAN}{ban_status.get('reports_sent', 0)}")
                
                # Report Generator Status
                print(f"{Fore.WHITE}Report Generator: {Fore.GREEN if report_stats['is_active'] else Fore.YELLOW}{'ACTIVE' if report_stats['is_active'] else 'IDLE'}")
                print(f"{Fore.WHITE}Generated Reports: {Fore.CYAN}{report_stats['generated_reports']}")
                
                # System Status
                print(f"{Fore.WHITE}System Score: {Fore.CYAN}{system_status['performance_score']}/100")
                print(f"{Fore.WHITE}CPU Usage: {Fore.CYAN}{system_status['metrics']['cpu_percent']}%")
                
                # Elapsed Time
                elapsed = time.time() - start_time
                print(f"{Fore.WHITE}Elapsed Time: {Fore.CYAN}{elapsed:.1f}s")
                print(f"{Fore.CYAN}{'='*40}")
                
                # Check if operation completed
                if ban_status['status'] in ['COMPLETED', 'STOPPED', 'FAILED']:
                    print(f"\n{Fore.GREEN if ban_status['status'] == 'COMPLETED' else Fore.RED}[{ban_status['status']}] Operation finished!")
                    break
                
                # Wait before next update
                await asyncio.sleep(1)
                
            except Exception as e:
                print(f"{Fore.RED}Monitoring error: {e}")
                break
    
    async def stop_current_operation(self):
        """Stop current ban operation"""
        if self.current_operation:
            print(f"{Fore.YELLOW}[⚠️] Stopping current operation...")
            
            # Stop all components
            self.report_generator.stop_generation()
            
            # Find and stop active bans
            for ban_id, ban_data in self.ban_engine.active_bans.items():
                if ban_data['status'] not in ['COMPLETED', 'STOPPED', 'FAILED']:
                    self.ban_engine.stop_ban(ban_id)
            
            self.current_operation['status'] = 'stopped'
            self.current_operation['stopped_at'] = datetime.now().isoformat()
            
            print(f"{Fore.GREEN}[✓] Operation stopped")
            return True
        
        print(f"{Fore.YELLOW}[ℹ️] No active operation to stop")
        return False
    
    def get_dashboard_data(self) -> Dict:
        """Get data for web dashboard"""
        return {
            'system_status': self.system.get_system_status(),
            'active_bans': len([b for b in self.ban_engine.active_bans.values() 
                               if b['status'] not in ['COMPLETED', 'STOPPED', 'FAILED']]),
            'total_banned': len(self.ban_engine.banned_groups),
            'total_reports': self.ban_engine.report_count,
            'recent_logs': self.system.get_system_logs(20),
            'performance_history': self.system.performance_metrics[-50:],
            'proxy_count': len(self.ban_engine.proxy_list),
            'current_operation': self.current_operation,
            'exploit_status': self.exploit_engine.get_status(),
            'protocol_alerts': self.protocol_monitor.get_alerts()
        }
    
    def shutdown(self, signum=None, frame=None):
        """Graceful shutdown"""
        print(f"\n{Fore.YELLOW}[⚠️] Shutdown signal received...")
        
        self.running = False
        
        # Stop all operations
        asyncio.create_task(self.stop_current_operation())
        
        # Save system state
        self.system.save_system_state()
        
        # Close sessions
        if hasattr(self.ban_engine, 'session') and self.ban_engine.session:
            asyncio.create_task(self.ban_engine.session.close())
        
        print(f"{Fore.GREEN}[✓] System shutdown complete")
        sys.exit(0)

async def main():
    """Main entry point"""
    app = WhatsAppGroupBan()
    
    try:
        # Initialize system
        await app.initialize()
        
        # Interactive mode
        while app.running:
            print(f"\n{Fore.CYAN}{'='*60}")
            print(f"{Fore.YELLOW}🎮 INTERACTIVE MODE")
            print(f"{Fore.CYAN}{'='*60}")
            print(f"{Fore.WHITE}1. Start Group Ban")
            print(f"{Fore.WHITE}2. Stop Current Operation")
            print(f"{Fore.WHITE}3. View Dashboard")
            print(f"{Fore.WHITE}4. View Banned History")
            print(f"{Fore.WHITE}5. Reset History")
            print(f"{Fore.WHITE}6. System Status")
            print(f"{Fore.WHITE}7. Exit")
            print(f"{Fore.CYAN}{'-'*60}")
            
            choice = input(f"{Fore.GREEN}Select option (1-7): {Style.RESET_ALL}").strip()
            
            if choice == "1":
                link = input(f"{Fore.CYAN}Enter WhatsApp group link: {Style.RESET_ALL}").strip()
                intensity = input(f"{Fore.CYAN}Intensity (low/medium/high/extreme): {Style.RESET_ALL}").strip().lower()
                
                if not intensity in ['low', 'medium', 'high', 'extreme']:
                    intensity = 'extreme'
                
                try:
                    await app.start_ban_operation(link, intensity)
                except Exception as e:
                    print(f"{Fore.RED}Error: {e}")
                    
            elif choice == "2":
                await app.stop_current_operation()
                
            elif choice == "3":
                dashboard = app.get_dashboard_data()
                print(json.dumps(dashboard, indent=2, default=str))
                
            elif choice == "4":
                history = app.ban_engine.get_banned_history()
                for i, ban in enumerate(history[-10:]):
                    print(f"{i+1}. {ban['invite_code']} - {ban['banned_at']}")
                    
            elif choice == "5":
                app.ban_engine.reset_banned_history()
                app.system.clear_logs()
                print(f"{Fore.GREEN}[✓] History reset")
                
            elif choice == "6":
                status = app.system.get_system_status()
                print(f"Status: {status['overall_status']}")
                print(f"Uptime: {status['uptime']:.1f}s")
                print(f"Performance: {status['performance_score']}/100")
                
            elif choice == "7":
                app.shutdown()
                break
                
    except KeyboardInterrupt:
        app.shutdown()
    except Exception as e:
        print(f"{Fore.RED}Fatal error: {e}")
        app.shutdown()

if __name__ == "__main__":
    asyncio.run(main())
