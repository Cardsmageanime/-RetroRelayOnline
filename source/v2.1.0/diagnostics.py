"""Local diagnostics; no telemetry or automatic browser changes."""
import json
import platform
import sys
import os
import subprocess

PROFILES = {
    'Economy': {'animations': False, 'target_mb': 1024},
    'Balanced': {'animations': True, 'target_mb': 2048},
    'Gaming': {'animations': False, 'target_mb': 4096},
    'Maximum': {'animations': True, 'target_mb': 8192},
}

def hardware_report():
    report = {'os': platform.platform(), 'python': sys.version.split()[0], 'logical_cpus': os.cpu_count(), 'gpu': 'Not detected'}
    try:
        result = subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total','--format=csv,noheader'], capture_output=True, text=True, timeout=3, check=True, creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        report['gpu'] = result.stdout.strip() or 'No GPU returned'
    except (OSError, subprocess.SubprocessError):
        pass
    return json.dumps(report, indent=2)
