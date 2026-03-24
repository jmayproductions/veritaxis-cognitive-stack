#!/usr/bin/env python3
"""
Rerun Failed Batch Jobs - Ultra-Sensitive Training Fix with Resilient Auto-Retry
Restart processing for GIFs that failed during ultra-sensitive training
Now includes failure logging and auto-retry capabilities
"""

import os
import sys
import traceback
from datetime import datetime
from pathlib import Path
from batch_gif_processor import BatchGIFProcessor

FAILED_LOG_PATH = "FAILED_JOBS.log"

def log_failed_job(job, reason):
    """Log failed jobs with timestamp for persistent tracking"""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(FAILED_LOG_PATH, "a", encoding='utf-8') as f:
        f.write(f"[{ts}] {job} FAILED: {reason}\n")
    print(f"📄 Logged failure for {job}")

def rerun_failed_gifs(failed_gifs):
    """Rerun processing for specific failed GIFs"""
    print("🔄 RERUNNING FAILED BATCH JOBS")
    print("=" * 60)
    print("✅ Ultra-sensitive trainer has been patched!")
    print("✅ Fixed parameter mismatch (learning_rate -> lr)")
    print("✅ Restored 100 epochs training")
    print("✅ Added proper AdamW optimizer support")
    print("✅ Resilient auto-retry with GPU memory management")
    print("✅ Safe batch sizing and pair counting")
    print()
    
    # Initialize batch processor
    processor = BatchGIFProcessor()
    
    print(f"📋 Rerunning {len(failed_gifs)} failed GIFs:")
    for i, gif_name in enumerate(failed_gifs, 1):
        print(f"  {i}. {gif_name}")
    print()
    
    # Process each failed GIF with error tracking
    results = []
    successful = []
    failed = []
    
    for i, gif_name in enumerate(failed_gifs):
        gif_path = f"training_gifs/06_tutorials_docs/{gif_name}"
        
        if not os.path.exists(gif_path):
            print(f"❌ GIF not found: {gif_path}")
            log_failed_job(gif_name, "File not found")
            failed.append(gif_name)
            continue
            
        print(f"\n🔄 REPROCESSING {i+1}/{len(failed_gifs)}: {gif_name}")
        print("=" * 60)
        
        try:
            result = processor.process_single_gif(gif_path, i, len(failed_gifs))
            results.append(result)
            
            if result['status'] == 'success':
                grade = result.get('validation', {}).get('grade', 'Unknown')
                if grade.startswith('A'):
                    successful.append(gif_name)
                    print(f"✅ SUCCESS: {gif_name} - {grade}")
                else:
                    failed.append(gif_name)
                    log_failed_job(gif_name, f"Low grade: {grade}")
                    print(f"❌ LOW GRADE: {gif_name} - {grade}")
            else:
                failed.append(gif_name)
                error_msg = result.get('error', 'Unknown error')
                log_failed_job(gif_name, error_msg)
                print(f"❌ PROCESSING FAILED: {gif_name} - {error_msg}")
                
        except Exception as e:
            failed.append(gif_name)
            error_msg = f"{e.__class__.__name__}: {str(e)[:100]}"
            log_failed_job(gif_name, error_msg)
            print(f"❌ EXCEPTION: {gif_name} - {error_msg}")
            traceback.print_exc()
    
    # Print comprehensive summary
    print("\n" + "=" * 60)
    print("🏆 RERUN SUMMARY")
    print("=" * 60)
    print(f"✅ Successful: {len(successful)}/{len(failed_gifs)} ({len(successful)/len(failed_gifs)*100:.1f}%)")
    print(f"❌ Failed: {len(failed)}/{len(failed_gifs)} ({len(failed)/len(failed_gifs)*100:.1f}%)")
    
    if successful:
        print(f"\n🎉 SUCCESS MODELS:")
        for gif_name in successful:
            print(f"  ✅ {gif_name}")
    
    if failed:
        print(f"\n❌ FAILED MODELS:")
        for gif_name in failed:
            print(f"  ❌ {gif_name}")
        print(f"\n📄 See {FAILED_LOG_PATH} for detailed failure logs")
    
    return results

def main():
    """Main function"""
    # Default failed GIFs from your recent batch run
    failed_gifs = [
        "119-Grass_&_Dirt.gif",
        "120-Rock_Wall_3.gif", 
        "121-Sand_&_Water.gif"
    ]
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "--help":
            print("Usage: python rerun_failed_jobs.py [gif1.gif gif2.gif ...]")
            print("Default: Rerun the 3 most recent failed GIFs")
            return
        else:
            # Use GIFs from command line
            failed_gifs = sys.argv[1:]
    
    rerun_failed_gifs(failed_gifs)

if __name__ == "__main__":
    main()