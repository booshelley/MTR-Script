#!/usr/bin/env python3
"""
Example usage of the MTR script
Shows how to use the script programmatically or via subprocess
"""

import subprocess
import json
import sys


def run_mtr_script_subprocess(target_ip: str) -> dict:
    """
    Run the MTR script as a subprocess and parse the JSON output.
    
    Args:
        target_ip: IP address or hostname to trace
        
    Returns:
        Dictionary containing the MTR results
    """
    result = subprocess.run(
        ['python3', 'mtr_script.py', target_ip],
        capture_output=True,
        text=True,
        timeout=90
    )
    
    return json.loads(result.stdout)


def main():
    """Example usage demonstration."""
    
    # Example 1: Test with Google DNS
    print("=" * 60)
    print("Example 1: Running MTR against Google DNS (8.8.8.8)")
    print("=" * 60)
    
    try:
        result = run_mtr_script_subprocess("8.8.8.8")
        
        if result['success']:
            print(f"✅ Success! Target: {result['target']}")
            print(f"Format: {result['format']}")
            
            # Display hop information
            data = result['data']
            if 'hops' in data:
                print(f"\nTotal hops: {data['total_hops']}")
                print("\nTop 5 hops:")
                for hop in data['hops'][:5]:
                    print(f"  Hop {hop['hop']}: {hop['host']} - "
                          f"Avg: {hop['avg']}ms, Loss: {hop['loss_percent']}%")
        else:
            print(f"❌ Error: {result['error']}")
            
    except subprocess.TimeoutExpired:
        print("❌ Script timed out")
    except json.JSONDecodeError as e:
        print(f"❌ Failed to parse JSON output: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    
    print("\n")
    
    # Example 2: Test with Cloudflare DNS
    print("=" * 60)
    print("Example 2: Running MTR against Cloudflare DNS (1.1.1.1)")
    print("=" * 60)
    
    try:
        result = run_mtr_script_subprocess("1.1.1.1")
        
        if result['success']:
            print(f"✅ Success! Target: {result['target']}")
            print(json.dumps(result['data'], indent=2))
        else:
            print(f"❌ Error: {result['error']}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n")
    
    # Example 3: Test with hostname
    print("=" * 60)
    print("Example 3: Running MTR against hostname (google.com)")
    print("=" * 60)
    
    try:
        result = run_mtr_script_subprocess("google.com")
        
        if result['success']:
            print(f"✅ Success! Target: {result['target']}")
            # Show summary
            data = result['data']
            if 'hops' in data:
                print(f"Total hops: {data['total_hops']}")
                last_hop = data['hops'][-1] if data['hops'] else None
                if last_hop:
                    print(f"Final destination: {last_hop['host']}")
                    print(f"Average latency: {last_hop['avg']}ms")
        else:
            print(f"❌ Error: {result['error']}")
            
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == '__main__':
    main()
