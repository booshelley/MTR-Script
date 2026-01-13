# MTR Script for Tines

A self-contained Python script to run MTR (My Traceroute) against a given IP address or hostname. Designed for use in Tines Stories but can be used standalone.

## Features

- ✅ **Self-contained**: No external Python dependencies
- ✅ **Multiple input methods**: Command line arguments or environment variables
- ✅ **Structured output**: Returns JSON for easy parsing in Tines
- ✅ **Dual format support**: Attempts JSON output first, falls back to text parsing
- ✅ **Input validation**: Validates IP addresses and hostnames
- ✅ **Error handling**: Comprehensive error handling with structured error messages
- ✅ **Python 3.9+ compatible**: Works with Python 3.9 and 3.13

## Prerequisites

### Install MTR

**macOS:**
```bash
brew install mtr
```

**Linux (Debian/Ubuntu):**
```bash
sudo apt-get install mtr
```

**Linux (RHEL/CentOS):**
```bash
sudo yum install mtr
```

### Python Version
- Python 3.9 or higher

## Usage

### Command Line
```bash
python mtr_script.py 8.8.8.8
```

### Environment Variable (Tines)
```bash
export IP_ADDRESS="8.8.8.8"
python mtr_script.py
```

Or:
```bash
export TARGET_IP="8.8.8.8"
python mtr_script.py
```

### Make Executable (Optional)
```bash
chmod +x mtr_script.py
./mtr_script.py 8.8.8.8
```

## Output Format

The script returns JSON output with the following structure:

### Success Response
```json
{
  "success": true,
  "target": "8.8.8.8",
  "data": {
    "target": "8.8.8.8",
    "hops": [
      {
        "hop": 1,
        "host": "192.168.1.1",
        "loss_percent": 0.0,
        "sent": 10,
        "last": 1.2,
        "avg": 1.5,
        "best": 1.0,
        "worst": 2.0,
        "stdev": 0.3
      }
    ],
    "total_hops": 15,
    "format": "parsed_text"
  },
  "format": "parsed_text",
  "raw_output": "..."
}
```

### Error Response
```json
{
  "success": false,
  "error": "Error message here",
  "data": null
}
```

## Tines Integration

### Action Configuration

1. **Create a Python action** in your Tines Story
2. **Set the code** to the contents of `mtr_script.py`
3. **Configure environment variables**:
   - `IP_ADDRESS`: The target IP or hostname (e.g., `<<receive_email.body.ip_address>>`)
4. **Parse the output** using the JSON result

### Example Tines Story Flow

1. **Email Received** → Trigger
2. **Extract IP Address** → Event Transform
3. **Run MTR Script** → Python Action (this script)
4. **Parse Results** → Event Transform
5. **Send Report** → Email Action

### Environment Variable in Tines
```python
# In Tines, reference the IP from a previous step:
IP_ADDRESS: <<receive_email.body.ip_address>>
```

## Customization

### Change Number of Pings
By default, the script sends 10 pings per hop. To modify this, edit the `count` parameter in the `main()` function:

```python
mtr_result = run_mtr(target_ip, count=20)  # Change to 20 pings
```

### Add DNS Resolution
The script uses `--no-dns` flag for faster execution. To enable DNS resolution, modify the `run_mtr_text()` function:

```python
# Remove '--no-dns' from the command
['mtr', '--report', '--report-cycles', str(count), target]
```

## Error Handling

The script handles the following error scenarios:
- Missing IP address input
- Invalid IP address format
- MTR not installed
- MTR command timeout (60 seconds)
- MTR execution failures

All errors are returned as JSON with `"success": false` and an error message.

## Exit Codes

- `0`: Success
- `1`: Error (check JSON output for details)

## Security Considerations

- The script validates input to prevent basic injection attempts
- Use with caution when accepting external input
- Consider implementing additional input sanitization for production use
- MTR requires elevated privileges on some systems

## Troubleshooting

### MTR Not Found
```
Error: MTR is not installed
```
**Solution**: Install MTR using the package manager for your OS (see Prerequisites)

### Permission Denied
```
Error: Permission denied
```
**Solution**: MTR may require sudo privileges. Consider:
- Running with sudo (not recommended in Tines)
- Setting MTR capabilities: `sudo setcap cap_net_raw+ep $(which mtr)`

### Timeout Error
```
Error: MTR command timed out after 60 seconds
```
**Solution**: The target may be unreachable or experiencing high latency. Check network connectivity.

## License

MIT License - Free to use and modify

## Support

For issues or questions, please refer to the MTR documentation:
- MTR GitHub: https://github.com/traviscross/mtr
- MTR Man Page: `man mtr`
