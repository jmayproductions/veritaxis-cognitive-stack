#!/usr/bin/env python3
"""
Rerun from Failed Log - Automatic Recovery
Reads FAILED_JOBS.log and automatically reruns all previously failed jobs
"""

import os
import sys
from rerun_failed_jobs import rerun_failed_gifs, FAILED_LOG_PATH

def read_failed_jobs():
    """Read failed job names from the persistent log"""
    if not os.path.exists(FAILED_LOG_PATH):
        print("✅ No failed jobs log found - all jobs completed successfully!")
        return []
    
    jobs = []
    with open(FAILED_LOG_PATH, "r", encoding='utf-8') as f:
        for line in f:
            if "FAILED:" in line:
                # Extract job name from log line
                # Format: [timestamp] job_name FAILED: reason
                try:
                    job = line.split("FAILED:")[0].strip().split("]")[-1].strip()
                    if job and job not in jobs:
                        jobs.append(job)
                except:
                    continue
    
    return jobs

def clear_failed_log():
    """Clear the failed jobs log after successful processing"""
    if os.path.exists(FAILED_LOG_PATH):
        try:
            os.remove(FAILED_LOG_PATH)
            print(f"🗑️ Cleared failed jobs log")
        except:
            print(f"⚠️ Could not clear {FAILED_LOG_PATH}")

def main():
    """Main entry point"""
    print("🔁 AUTOMATIC FAILURE RECOVERY")
    print("=" * 60)
    print("📄 Reading failed jobs from persistent log...")
    
    failed_jobs = read_failed_jobs()
    
    if not failed_jobs:
        print("✅ No failed jobs to re-run.")
        return
    
    print(f"🔍 Found {len(failed_jobs)} failed jobs:")
    for i, job in enumerate(failed_jobs, 1):
        print(f"  {i}. {job}")
    
    # Confirm before processing
    if len(sys.argv) == 1:  # No command line args
        response = input(f"\n🤔 Re-run all {len(failed_jobs)} failed jobs? [y/N]: ")
        if response.lower() not in ['y', 'yes']:
            print("❌ Cancelled by user")
            return
    
    print(f"\n🚀 Re-running {len(failed_jobs)} failed jobs from log...")
    
    # Rerun all failed jobs
    results = rerun_failed_gifs(failed_jobs)
    
    # Check results
    if results:
        successful_count = sum(1 for r in results if r.get('status') == 'success')
        if successful_count == len(failed_jobs):
            print(f"\n🎉 ALL JOBS COMPLETED SUCCESSFULLY!")
            print("🗑️ Clearing failed jobs log...")
            clear_failed_log()
        else:
            print(f"\n⚠️ Some jobs still failed - check {FAILED_LOG_PATH} for details")

if __name__ == "__main__":
    main()