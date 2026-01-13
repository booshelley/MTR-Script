# Tines Setup Guide

Step-by-step guide to integrate the MTR script into a Tines Story.

## Prerequisites

1. Tines account with Python action support
2. MTR installed on the Tines runner/agent
3. The `mtr_script.py` file

## Story Setup

### 1. Email Trigger

Create an email webhook to receive the trigger email.

**Email Trigger Configuration:**
- Name: `receive_email`
- Type: Webhook (Email)
- Expected format: Email body should contain IP address

### 2. Extract IP Address

Create an Event Transform action to extract the IP address from the email.

**Event Transform Configuration:**
- Name: `extract_ip`
- Mode: Extract
- Path: `body` or wherever the IP is located in the email
- Pattern: Extract IP address using regex or text extraction

**Example extraction:**
```liquid
{
  "ip_address": "{{receive_email.body | regex_extract: '\b(?:\d{1,3}\.){3}\d{1,3}\b'}}"
}
```

### 3. Run MTR Script

Create a Python action to run the MTR script.

**Python Action Configuration:**
- Name: `run_mtr`
- Python Version: 3.9 or 3.13
- Code: Copy the entire contents of `mtr_script.py`

**Environment Variables:**
```liquid
IP_ADDRESS: <<extract_ip.ip_address>>
```

**Alternative: Pass as stdin or modify the script:**
You can also modify the script to read from stdin if Tines prefers that method:

```python
# Add this to the main() function:
if not sys.stdin.isatty():
    input_data = json.load(sys.stdin)
    target_ip = input_data.get('ip_address') or input_data.get('target')
```

### 4. Parse MTR Results

Create an Event Transform to parse the MTR results.

**Event Transform Configuration:**
- Name: `parse_results`
- Mode: Advanced

**Example parsing:**
```liquid
{
  "success": "{{run_mtr.success}}",
  "target": "{{run_mtr.target}}",
  "total_hops": "{{run_mtr.data.total_hops}}",
  "hops": "{{run_mtr.data.hops}}",
  "summary": "MTR completed with {{run_mtr.data.total_hops}} hops to {{run_mtr.target}}"
}
```

### 5. Send Results (Email)

Create an email action to send the results.

**Email Action Configuration:**
- Name: `send_results`
- To: Your email or recipient
- Subject: `MTR Results for {{parse_results.target}}`
- Body:

```liquid
MTR Trace Results
=================

Target: {{parse_results.target}}
Status: {{parse_results.success}}
Total Hops: {{parse_results.total_hops}}

Hop Details:
{% for hop in parse_results.hops %}
Hop {{hop.hop}}: {{hop.host}}
  - Latency: {{hop.avg}}ms (best: {{hop.best}}ms, worst: {{hop.worst}}ms)
  - Packet Loss: {{hop.loss_percent}}%
  - Jitter (StdDev): {{hop.stdev}}ms
{% endfor %}

Generated at: {{NOW}}
```

## Complete Story Flow

```
[Email Received] 
    ↓
[Extract IP Address]
    ↓
[Run MTR Script] ← Python Action with mtr_script.py
    ↓
[Parse Results]
    ↓
    ├─→ [Success] → [Send Results Email]
    └─→ [Error] → [Send Error Notification]
```

## Advanced Configuration

### Error Handling

Add a Trigger action to handle errors:

**Trigger Configuration:**
- Name: `handle_error`
- Condition: `{{run_mtr.success}} == false`

**Error Notification Email:**
```liquid
MTR Script Error

Target: {{extract_ip.ip_address}}
Error: {{run_mtr.error}}

Please check:
1. Is MTR installed on the runner?
2. Is the IP address valid?
3. Are there network connectivity issues?
```

### Conditional Logic

Add conditions for different scenarios:

```liquid
{% if run_mtr.success == true %}
  {% if run_mtr.data.total_hops > 20 %}
    Alert: High hop count detected
  {% endif %}
  
  {% for hop in run_mtr.data.hops %}
    {% if hop.loss_percent > 5 %}
      Warning: Hop {{hop.hop}} ({{hop.host}}) has {{hop.loss_percent}}% packet loss
    {% endif %}
  {% endfor %}
{% endif %}
```

### Store Results in Database

Add a database action to store results:

**Database Action:**
```liquid
{
  "timestamp": "{{NOW}}",
  "target": "{{run_mtr.target}}",
  "total_hops": "{{run_mtr.data.total_hops}}",
  "success": "{{run_mtr.success}}",
  "data": "{{run_mtr.data | json}}"
}
```

## Testing

### Test Email Format

Send a test email with this body:

```
Please run MTR for IP: 8.8.8.8

Additional context:
Network issues reported at this IP.
```

### Manual Trigger

You can also trigger manually in Tines by providing:

```json
{
  "body": "8.8.8.8"
}
```

Or:

```json
{
  "ip_address": "8.8.8.8"
}
```

## Troubleshooting

### MTR Not Found

If you get "MTR is not installed" error:

1. Check if MTR is available on the Tines runner
2. Contact Tines support to install MTR on the runner
3. Alternatively, use a custom Docker image with MTR pre-installed

### Timeout Issues

If the script times out:

1. Increase the timeout in the Python action settings
2. Reduce the number of ping cycles (modify `count` parameter)
3. Check if the target IP is reachable

### Permission Issues

If you get permission errors:

1. MTR requires raw socket access
2. Ensure the Tines runner has proper permissions
3. Consider using `mtr-packet` mode instead of `mtr`

## Security Considerations

1. **Input Validation**: The script validates IP addresses, but add additional checks in Tines
2. **Rate Limiting**: Add rate limiting to prevent abuse
3. **Allowed Targets**: Consider maintaining an allowlist of IP ranges
4. **Logging**: Log all MTR requests for audit purposes

## Example Story JSON

```json
{
  "agents": [
    {
      "type": "trigger",
      "name": "receive_email",
      "options": {
        "rules": [
          {
            "type": "regex",
            "path": "subject",
            "value": "MTR Request"
          }
        ]
      }
    },
    {
      "type": "event_transform",
      "name": "extract_ip",
      "options": {
        "mode": "extract",
        "matchers": [
          {
            "path": "{{receive_email.body}}",
            "regexp": "\\b(?:\\d{1,3}\\.){3}\\d{1,3}\\b",
            "to": "ip_address"
          }
        ]
      }
    },
    {
      "type": "python",
      "name": "run_mtr",
      "options": {
        "code": "<<PASTE_MTR_SCRIPT_HERE>>",
        "env": {
          "IP_ADDRESS": "{{extract_ip.ip_address}}"
        }
      }
    }
  ]
}
```

## Support

For Tines-specific issues, contact Tines support.
For script issues, refer to the main README.md file.
