VoidGate — IP / executor gated script host

1) Edit config.json
   - Replace YOUR.PUBLIC.IP.HERE with your public IP (google "what is my ip")
   - Optional: set "shared_secret": "long-random-string"

2) Install + run on YOUR machine/VPS:
   pip install -r requirements.txt
   python app.py

3) Load from executor (only works if UA matches or IP allowlisted or secret header):
   loadstring(game:HttpGet("http://YOUR_VPS_IP:8787/raw"))()

   With secret:
   loadstring(game:HttpGet("http://YOUR_VPS_IP:8787/raw", false, {["X-Void-Key"]="your-secret"}))()
   (header support depends on executor HttpGet)

4) Anyone else hitting the URL gets:
   fuck off skids Angle daddy on top

Notes:
- This is NOT military-grade auth. IPs change; proxies exist; UA can be spoofed.
- For stricter lock: allowed_ips only + shared_secret, set allow_executor_ua to false.
- Put nginx/caddy in front with TLS if you use a domain.
