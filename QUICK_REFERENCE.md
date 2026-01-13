# Quick Reference Card

## Basic Usage

```bash
# Run against IP address
python mtr_script.py 8.8.8.8

# Run against hostname
python mtr_script.py google.com

# Using environment variable
export IP_ADDRESS="8.8.8.8"
python mtr_script.py

# Make executable and run
chmod +x mtr_script.py
./mtr_script.py 1.1.1.1
```

## Common Targets for Testing

```bash
# Google DNS
python mtr_script.py 8.8.8.8

# Cloudflare DNS
python mtr_script.py 1.1.1.1

# OpenDNS
python mtr_script.py 208.67.222.222

# Quad9 DNS
python mtr_script.py 9.9.9.9
```

## Output Examples

### Success Output
```json
{
  "success": true,
  "target": "8.8.8.8",
  "data": {...},
  "format": "parsed_text"
}
```

### Error Output
```json
{
  "success": false,
  "error": "Invalid IP address",
  "data": null
}
```

## Parsing Results (jq)

```bash
# Get success status
python mtr_script.py 8.8.8.8 | jq '.success'

# Get total hop count
python mtr_script.py 8.8.8.8 | jq '.data.total_hops'

# Get all hop IPs
python mtr_script.py 8.8.8.8 | jq '.data.hops[].host'

# Get hops with packet loss
python mtr_script.py 8.8.8.8 | jq '.data.hops[] | select(.loss_percent > 0)'

# Get average latency of last hop
python mtr_script.py 8.8.8.8 | jq '.data.hops[-1].avg'
```

## Tines Configuration

### Environment Variables
```liquid
IP_ADDRESS: <<extract_ip.ip_address>>
```

### Accessing Results
```liquid
Success: {{run_mtr.success}}
Target: {{run_mtr.target}}
Hop Count: {{run_mtr.data.total_hops}}
```

### Iteration
```liquid
{% for hop in run_mtr.data.hops %}
  Hop {{hop.hop}}: {{hop.host}} ({{hop.avg}}ms)
{% endfor %}
```

## Common Issues & Fixes

| Issue | Solution |
|-------|----------|
| "MTR is not installed" | `brew install mtr` (macOS) or `apt-get install mtr` (Linux) |
| "Permission denied" | Run with sudo or `setcap cap_net_raw+ep $(which mtr)` |
| "Timeout" | Check network connectivity or increase timeout in code |
| "Invalid IP address" | Verify IP format (e.g., 192.168.1.1) |

## Python Integration

```python
import subprocess
import json

# Run and get results
result = subprocess.run(
    ['python3', 'mtr_script.py', '8.8.8.8'],
    capture_output=True,
    text=True
)
data = json.loads(result.stdout)

# Check success
if data['success']:
    print(f"Completed {data['data']['total_hops']} hops")
else:
    print(f"Error: {data['error']}")
```

## Customization Quick Tips

### Change ping count (edit mtr_script.py)
```python
# Line ~240 in main()
mtr_result = run_mtr(target_ip, count=20)  # Default is 10
```

### Enable DNS resolution
```python
# Line ~105 in run_mtr_text()
# Remove '--no-dns' from command list
['mtr', '--report', '--report-cycles', str(count), target]
```

### Change timeout
```python
# Line ~93 and ~118
timeout=120  # Change from 60 to 120 seconds
```

## File Structure

```
MTR Script/
├── mtr_script.py          # Main script
├── README.md              # Full documentation
├── TINES_SETUP.md        # Tines integration guide
├── QUICK_REFERENCE.md    # This file
├── example_usage.py       # Usage examples
├── requirements.txt       # Dependencies (none)
└── .gitignore            # Git ignore rules
```

## Support & Resources

- **MTR Documentation**: `man mtr` or https://github.com/traviscross/mtr
- **Python Docs**: https://docs.python.org/3/
- **Tines Docs**: https://www.tines.com/docs

## Version Info

- Python: 3.9+
- MTR: Any version with `--report` support
- OS: macOS, Linux (Windows via WSL)
