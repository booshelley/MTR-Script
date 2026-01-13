#!/usr/bin/env python3
"""
MTR Script for Tines
Self-contained script to run MTR (My Traceroute) against a given IP address.
Compatible with Python 3.9 and 3.13.

Usage:
    1. Command line: python mtr_script.py <IP_ADDRESS>
    2. Tines event (stdin): echo '{"target_ip":"1.1.1.1"}' | python mtr_script.py
    3. Environment variable: IP_ADDRESS=1.1.1.1 python mtr_script.py
    4. Environment variable: TARGET_IP=1.1.1.1 python mtr_script.py
"""

import subprocess
import json
import sys
import os
import re
from typing import Dict, List, Any, Optional


def check_mtr_installed() -> bool:
    """Check if MTR is installed on the system."""
    try:
        result = subprocess.run(
            ['which', 'mtr'],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except Exception:
        return False


def validate_ip_address(ip: str) -> bool:
    """
    Validate if the input is a valid IP address or hostname.
    
    Args:
        ip: IP address or hostname to validate
        
    Returns:
        True if valid, False otherwise
    """
    # Basic validation for IPv4
    ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if re.match(ipv4_pattern, ip):
        octets = ip.split('.')
        return all(0 <= int(octet) <= 255 for octet in octets)
    
    # Basic validation for IPv6
    ipv6_pattern = r'^([0-9a-fA-F]{0,4}:){2,7}[0-9a-fA-F]{0,4}$'
    if re.match(ipv6_pattern, ip):
        return True
    
    # Allow hostnames (basic check)
    hostname_pattern = r'^[a-zA-Z0-9][a-zA-Z0-9\-\.]*[a-zA-Z0-9]$'
    if re.match(hostname_pattern, ip):
        return True
    
    return False


def run_mtr_json(target: str, count: int = 10) -> Optional[Dict[str, Any]]:
    """
    Run MTR with JSON output format.
    
    Args:
        target: IP address or hostname to trace
        count: Number of pings per hop (default: 10)
        
    Returns:
        Parsed JSON output from MTR or None if JSON format not supported
    """
    try:
        result = subprocess.run(
            ['mtr', '--json', '--report', '--report-cycles', str(count), target],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            return json.loads(result.stdout)
        else:
            # JSON format might not be supported, return None
            return None
    except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError):
        return None


def run_mtr_text(target: str, count: int = 10) -> str:
    """
    Run MTR with text report format.
    
    Args:
        target: IP address or hostname to trace
        count: Number of pings per hop (default: 10)
        
    Returns:
        Text output from MTR
    """
    result = subprocess.run(
        ['mtr', '--report', '--report-cycles', str(count), '--no-dns', target],
        capture_output=True,
        text=True,
        timeout=60
    )
    
    if result.returncode != 0:
        raise RuntimeError(f"MTR failed with error: {result.stderr}")
    
    return result.stdout


def parse_mtr_text(mtr_output: str, target: str) -> Dict[str, Any]:
    """
    Parse MTR text output into structured format.
    
    Args:
        mtr_output: Raw text output from MTR
        target: Target IP/hostname
        
    Returns:
        Structured dictionary with MTR results
    """
    lines = mtr_output.strip().split('\n')
    hops = []
    
    # Skip header lines and parse hop data
    data_started = False
    for line in lines:
        # Look for lines that start with hop number
        if re.match(r'^\s*\d+\.', line):
            data_started = True
            parts = line.split()
            if len(parts) >= 7:
                try:
                    hop = {
                        'hop': int(parts[0].rstrip('.')),
                        'host': parts[1],
                        'loss_percent': float(parts[2].rstrip('%')),
                        'sent': int(parts[3]),
                        'last': float(parts[4]),
                        'avg': float(parts[5]),
                        'best': float(parts[6]),
                        'worst': float(parts[7]) if len(parts) > 7 else float(parts[6]),
                        'stdev': float(parts[8]) if len(parts) > 8 else 0.0
                    }
                    hops.append(hop)
                except (ValueError, IndexError):
                    continue
    
    return {
        'target': target,
        'hops': hops,
        'total_hops': len(hops),
        'format': 'parsed_text'
    }


def run_mtr(target: str, count: int = 10) -> Dict[str, Any]:
    """
    Run MTR against target and return structured results.
    
    Args:
        target: IP address or hostname to trace
        count: Number of pings per hop (default: 10)
        
    Returns:
        Structured dictionary with MTR results
    """
    # Try JSON format first
    json_result = run_mtr_json(target, count)
    if json_result:
        return {
            'success': True,
            'target': target,
            'data': json_result,
            'format': 'json'
        }
    
    # Fall back to text format
    text_result = run_mtr_text(target, count)
    parsed_result = parse_mtr_text(text_result, target)
    
    return {
        'success': True,
        'target': target,
        'data': parsed_result,
        'format': 'parsed_text',
        'raw_output': text_result
    }


def main():
    """Main entry point for the script."""
    # Get IP address from command line argument, stdin JSON, or environment variable
    target_ip = None
    
    # Priority 1: Command line argument
    if len(sys.argv) > 1:
        target_ip = sys.argv[1]
    # Priority 2: Read from stdin (Tines event payload)
    elif not sys.stdin.isatty():
        try:
            stdin_data = sys.stdin.read()
            if stdin_data.strip():
                event_data = json.loads(stdin_data)
                # Try both lowercase and uppercase variants
                target_ip = event_data.get('target_ip') or event_data.get('TARGET_IP')
        except (json.JSONDecodeError, Exception):
            pass  # Fall through to environment variables
    # Priority 3: Environment variables
    if not target_ip and 'IP_ADDRESS' in os.environ:
        target_ip = os.environ['IP_ADDRESS']
    elif not target_ip and 'TARGET_IP' in os.environ:
        target_ip = os.environ['TARGET_IP']
    
    # Result dictionary for structured output
    result = {
        'success': False,
        'error': None,
        'data': None
    }
    
    try:
        # Validate input
        if not target_ip:
            result['error'] = 'No IP address provided. Use: python mtr_script.py <IP_ADDRESS> or set IP_ADDRESS environment variable'
            print(json.dumps(result, indent=2))
            sys.exit(1)
        
        # Validate IP address format
        if not validate_ip_address(target_ip):
            result['error'] = f'Invalid IP address or hostname: {target_ip}'
            print(json.dumps(result, indent=2))
            sys.exit(1)
        
        # Check if MTR is installed
        if not check_mtr_installed():
            result['error'] = 'MTR is not installed. Please install it using: brew install mtr (macOS) or apt-get install mtr (Linux)'
            print(json.dumps(result, indent=2))
            sys.exit(1)
        
        # Run MTR
        mtr_result = run_mtr(target_ip)
        result = mtr_result
        
        # Output JSON result
        print(json.dumps(result, indent=2))
        sys.exit(0)
        
    except subprocess.TimeoutExpired:
        result['error'] = 'MTR command timed out after 60 seconds'
        print(json.dumps(result, indent=2))
        sys.exit(1)
        
    except RuntimeError as e:
        result['error'] = str(e)
        print(json.dumps(result, indent=2))
        sys.exit(1)
        
    except Exception as e:
        result['error'] = f'Unexpected error: {str(e)}'
        print(json.dumps(result, indent=2))
        sys.exit(1)


if __name__ == '__main__':
    main()
