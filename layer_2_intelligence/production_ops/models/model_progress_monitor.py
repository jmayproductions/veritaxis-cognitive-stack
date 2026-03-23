#!/usr/bin/env python3
"""
Real-Time Model Progress Monitor
Interactive dashboard for monitoring all model training progress and improvements
"""

import time
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import threading
from pathlib import Path

from model_progress_tracker import ModelProgressTracker
from model_improvement_system import ModelImprovementSystem

class ModelProgressMonitor:
    """Real-time monitoring dashboard for model training progress"""
    
    def __init__(self, update_interval: int = 30):
        self.update_interval = update_interval
        self.progress_tracker = ModelProgressTracker()
        self.improvement_system = ModelImprovementSystem(self.progress_tracker)
        
        self.running = False
        self.monitor_thread = None
        
        print("🖥️ Model Progress Monitor initialized")

    def start_monitoring(self):
        """Start real-time monitoring"""
        if self.running:
            print("⚠️ Monitor already running!")
            return
            
        self.running = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop)
        self.monitor_thread.daemon = True
        self.monitor_thread.start()
        
        print(f"🚀 Started real-time monitoring (update interval: {self.update_interval}s)")

    def stop_monitoring(self):
        """Stop monitoring"""
        self.running = False
        if self.monitor_thread:
            self.monitor_thread.join()
        print("⏹️ Monitoring stopped")

    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.running:
            try:
                self._display_dashboard()
                time.sleep(self.update_interval)
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Monitor error: {e}")
                time.sleep(5)

    def _display_dashboard(self):
        """Display real-time dashboard"""
        # Clear screen (works on most terminals)
        os.system('cls' if os.name == 'nt' else 'clear')
        
        print("=" * 80)
        print("🖥️  REAL-TIME MODEL TRAINING PROGRESS MONITOR")
        print("=" * 80)
        print(f"⏰ Last Update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Get current summary
        summary = self.progress_tracker.get_training_summary(days=1)  # Last 24 hours
        
        # Overall statistics
        print("📊 OVERALL STATISTICS (Last 24 Hours)")
        print("-" * 50)
        total = summary['total_models']
        success_rate = summary['success_rate']
        print(f"   Total Models: {total}")
        print(f"   Success Rate: {success_rate:.1f}%")
        print()
        
        # Status distribution
        print("📈 STATUS DISTRIBUTION")
        print("-" * 30)
        status_dist = summary['status_distribution']
        for status, count in status_dist.items():
            percentage = (count / max(1, total)) * 100
            bar = "█" * int(percentage / 5)  # Scale bar
            print(f"   {status.title():12} {count:3d} {bar} {percentage:.1f}%")
        print()
        
        # Grade distribution
        if summary['grade_distribution']:
            print("🏆 GRADE DISTRIBUTION")
            print("-" * 25)
            grade_dist = summary['grade_distribution']
            grade_order = ['A', 'B', 'C', 'D', 'F']
            for grade in grade_order:
                count = grade_dist.get(grade, 0)
                if count > 0:
                    percentage = (count / max(1, sum(grade_dist.values()))) * 100
                    bar = "★" * int(percentage / 10)
                    print(f"   Grade {grade:1} {count:3d} {bar} {percentage:.1f}%")
            print()
        
        # Active training sessions
        active_models = self._get_active_training_sessions()
        if active_models:
            print("🚂 ACTIVE TRAINING SESSIONS")
            print("-" * 35)
            for model_info in active_models[:10]:  # Show top 10
                elapsed = self._calculate_elapsed_time(model_info['started_at'])
                print(f"   {model_info['model_id'][:30]:30} | {elapsed}")
            if len(active_models) > 10:
                print(f"   ... and {len(active_models) - 10} more")
            print()
        
        # Models needing improvement
        needing_improvement = self.progress_tracker.get_models_needing_improvement(threshold_score=6.0)
        if needing_improvement:
            print("🔧 MODELS NEEDING IMPROVEMENT")
            print("-" * 40)
            critical = [m for m in needing_improvement if m['readiness_score'] < 3.0]
            moderate = [m for m in needing_improvement if 3.0 <= m['readiness_score'] < 6.0]
            
            print(f"   Critical (< 3.0):  {len(critical):3d} models")
            print(f"   Moderate (< 6.0):  {len(moderate):3d} models")
            print(f"   Total needing help: {len(needing_improvement):3d} models")
            print()
        
        # Top performing models
        top_models = summary['top_performing_models'][:5]
        if top_models:
            print("🏅 TOP PERFORMING MODELS")
            print("-" * 30)
            for i, model in enumerate(top_models, 1):
                score = model['readiness_score']
                grade = model.get('grade', 'N/A')
                gif_name = Path(model['gif_source']).stem[:25]
                print(f"   {i}. {gif_name:25} | Score: {score:4.1f} | Grade: {grade}")
            print()
        
        # Recent failures (last 2 hours)
        recent_failures = self._get_recent_failures(hours=2)
        if recent_failures:
            print("❌ RECENT FAILURES (Last 2 Hours)")
            print("-" * 40)
            for failure in recent_failures[:5]:
                model_id = failure['model_id'][:25]
                error = failure['error_message'][:40] if failure['error_message'] else 'Unknown error'
                print(f"   {model_id:25} | {error}")
            print()
        
        # Improvement recommendations ready to apply
        improvement_ready = self._get_improvement_ready_models()
        if improvement_ready:
            print("💡 IMPROVEMENT RECOMMENDATIONS READY")
            print("-" * 45)
            for model_info in improvement_ready[:3]:
                model_id = model_info['model_id'][:25]
                rec_count = len(model_info['recommendations'])
                print(f"   {model_id:25} | {rec_count} recommendations ready")
            print()
        
        # Footer with controls
        print("=" * 80)
        print("Controls: Ctrl+C to stop monitoring | Updates every 30 seconds")
        print("=" * 80)

    def _get_active_training_sessions(self) -> List[Dict]:
        """Get currently active training sessions"""
        with self.progress_tracker.db_path.open() as db:
            import sqlite3
            with sqlite3.connect(self.progress_tracker.db_path) as conn:
                cursor = conn.execute('''
                    SELECT model_id, started_at FROM training_records 
                    WHERE status = 'training' 
                    ORDER BY started_at DESC
                ''')
                
                return [{'model_id': row[0], 'started_at': row[1]} 
                       for row in cursor.fetchall()]

    def _get_recent_failures(self, hours: int = 2) -> List[Dict]:
        """Get recent training failures"""
        cutoff = datetime.now() - timedelta(hours=hours)
        
        with self.progress_tracker.db_path.open() as db:
            import sqlite3
            with sqlite3.connect(self.progress_tracker.db_path) as conn:
                cursor = conn.execute('''
                    SELECT model_id, error_message FROM training_records 
                    WHERE status = 'failed' AND completed_at >= ?
                    ORDER BY completed_at DESC
                ''', (cutoff,))
                
                return [{'model_id': row[0], 'error_message': row[1]} 
                       for row in cursor.fetchall()]

    def _get_improvement_ready_models(self) -> List[Dict]:
        """Get models with unapplied improvement recommendations"""
        with self.progress_tracker.db_path.open() as db:
            import sqlite3
            with sqlite3.connect(self.progress_tracker.db_path) as conn:
                cursor = conn.execute('''
                    SELECT r.model_id, COUNT(i.id) as rec_count
                    FROM training_records r
                    JOIN improvement_recommendations i ON r.model_id = i.model_id
                    WHERE r.status = 'completed' AND i.applied = 0
                    GROUP BY r.model_id
                    HAVING rec_count > 0
                    ORDER BY rec_count DESC
                ''')
                
                results = []
                for row in cursor.fetchall():
                    model_id, rec_count = row
                    results.append({
                        'model_id': model_id,
                        'recommendations': [f"recommendation_{i}" for i in range(rec_count)]
                    })
                return results

    def _calculate_elapsed_time(self, started_at: str) -> str:
        """Calculate elapsed time from start timestamp"""
        try:
            start_time = datetime.fromisoformat(started_at)
            elapsed = datetime.now() - start_time
            
            hours = elapsed.seconds // 3600
            minutes = (elapsed.seconds % 3600) // 60
            
            if elapsed.days > 0:
                return f"{elapsed.days}d {hours}h {minutes}m"
            elif hours > 0:
                return f"{hours}h {minutes}m"
            else:
                return f"{minutes}m"
        except:
            return "Unknown"

    def display_model_details(self, model_id: str):
        """Display detailed information for a specific model"""
        progress_data = self.progress_tracker.get_model_progress(model_id)
        if not progress_data:
            print(f"❌ Model {model_id} not found")
            return
            
        print("=" * 80)
        print(f"📋 DETAILED MODEL INFORMATION: {model_id}")
        print("=" * 80)
        
        main_record = progress_data['main_record']
        history = progress_data['training_history']
        recommendations = progress_data['recommendations']
        
        # Basic info
        print("📝 BASIC INFORMATION")
        print("-" * 25)
        print(f"   Model ID: {main_record['model_id']}")
        print(f"   GIF Source: {main_record['gif_source']}")
        print(f"   Status: {main_record['status']}")
        print(f"   Grade: {main_record.get('grade', 'N/A')}")
        print(f"   Started: {main_record['started_at']}")
        if main_record['completed_at']:
            print(f"   Completed: {main_record['completed_at']}")
        print()
        
        # Metrics
        if main_record['training_metrics']:
            metrics = json.loads(main_record['training_metrics'])
            print("📊 TRAINING METRICS")
            print("-" * 25)
            print(f"   Readiness Score: {metrics.get('readiness_score', 0):.2f}/10")
            print(f"   Creative Quality: {metrics.get('creative_quality', 0):.3f}")
            print(f"   Final Loss: {metrics.get('final_loss', 0):.4f}")
            print(f"   Epochs Trained: {metrics.get('epochs_trained', 0)}")
            print(f"   Training Time: {metrics.get('training_time_minutes', 0):.1f} min")
            print()
        
        # Training history summary
        if history:
            print("📈 TRAINING PROGRESS")
            print("-" * 25)
            losses = [h['loss'] for h in history if h['loss'] is not None]
            if losses:
                print(f"   Initial Loss: {losses[0]:.4f}")
                print(f"   Final Loss: {losses[-1]:.4f}")
                print(f"   Best Loss: {min(losses):.4f}")
                print(f"   Total Epochs: {len(losses)}")
            print()
        
        # Recommendations
        if recommendations:
            print("💡 IMPROVEMENT RECOMMENDATIONS")
            print("-" * 40)
            for i, rec in enumerate(recommendations[:5], 1):
                applied = "✅ Applied" if rec['applied'] else "⏳ Pending"
                print(f"   {i}. {rec['description'][:50]}")
                print(f"      Priority: {rec['priority']} | {applied}")
            print()
        
        # Error details
        if main_record.get('error_message'):
            print("❌ ERROR DETAILS")
            print("-" * 20)
            print(f"   {main_record['error_message']}")
            print()

    def interactive_mode(self):
        """Interactive mode for detailed model inspection"""
        print("🔍 Interactive Model Monitor")
        print("Commands: 'list' | 'details <model_id>' | 'improve <model_id>' | 'exit'")
        print()
        
        while True:
            try:
                command = input("Monitor> ").strip().lower()
                
                if command == 'exit':
                    break
                elif command == 'list':
                    self._show_model_list()
                elif command.startswith('details '):
                    model_id = command.split(' ', 1)[1]
                    self.display_model_details(model_id)
                elif command.startswith('improve '):
                    model_id = command.split(' ', 1)[1] 
                    self._run_improvement(model_id)
                elif command == 'help':
                    print("Commands:")
                    print("  list - Show all models")
                    print("  details <model_id> - Show detailed model info")
                    print("  improve <model_id> - Run improvement analysis")
                    print("  exit - Exit interactive mode")
                else:
                    print("Unknown command. Type 'help' for available commands.")
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")

    def _show_model_list(self):
        """Show list of recent models"""
        summary = self.progress_tracker.get_training_summary(days=7)
        print("\n📋 RECENT MODELS (Last 7 Days)")
        print("-" * 50)
        
        # Get all models from database
        with self.progress_tracker.db_path.open() as db:
            import sqlite3
            with sqlite3.connect(self.progress_tracker.db_path) as conn:
                cursor = conn.execute('''
                    SELECT model_id, status, grade, started_at 
                    FROM training_records 
                    WHERE started_at >= datetime('now', '-7 days')
                    ORDER BY started_at DESC LIMIT 20
                ''')
                
                for i, (model_id, status, grade, started_at) in enumerate(cursor.fetchall(), 1):
                    grade_str = grade or 'N/A'
                    print(f"   {i:2d}. {model_id[:30]:30} | {status:10} | Grade: {grade_str}")

    def _run_improvement(self, model_id: str):
        """Run improvement analysis for a model"""
        print(f"\n🔧 Running improvement analysis for: {model_id}")
        
        try:
            weaknesses = self.improvement_system.analyze_model_weaknesses(model_id)
            strategies = self.improvement_system.select_improvement_strategies(model_id)
            
            print(f"\n📊 Weaknesses identified:")
            for issue in weaknesses['primary_issues']:
                print(f"   • {issue} (primary)")
            for issue in weaknesses['secondary_issues']:
                print(f"   • {issue} (secondary)")
                
            print(f"\n💡 Recommended strategies:")
            for strategy in strategies:
                print(f"   • {strategy.name}: {strategy.description}")
                
        except Exception as e:
            print(f"❌ Improvement analysis failed: {e}")

def main():
    """Main CLI interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Model Progress Monitor')
    parser.add_argument('--mode', choices=['dashboard', 'interactive'], 
                       default='dashboard', help='Monitoring mode')
    parser.add_argument('--update-interval', type=int, default=30,
                       help='Dashboard update interval in seconds')
    parser.add_argument('--model-id', help='Show details for specific model')
    
    args = parser.parse_args()
    
    monitor = ModelProgressMonitor(update_interval=args.update_interval)
    
    try:
        if args.model_id:
            monitor.display_model_details(args.model_id)
        elif args.mode == 'dashboard':
            monitor.start_monitoring()
            # Keep main thread alive
            while monitor.running:
                time.sleep(1)
        elif args.mode == 'interactive':
            monitor.interactive_mode()
            
    except KeyboardInterrupt:
        print("\n👋 Monitoring stopped by user")
    finally:
        monitor.stop_monitoring()

if __name__ == "__main__":
    main()