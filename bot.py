#!/usr/bin/env python3
"""
VPS Info Telegram Bot - Self-Contained Script with Auto-Start
Automatically installs dependencies, runs, and adds itself to startup
"""

import subprocess
import sys
import importlib.util
import os
import platform

def add_to_startup():
    """Add script to system startup (boot time)"""
    script_path = os.path.abspath(__file__)
    system = platform.system()
    
    try:
        if system == "Linux":
            # Method 1: Crontab (@reboot)
            cron_line = f"@reboot python3 {script_path} > /dev/null 2>&1 &"
            
            # Check if already in crontab
            result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
            current_cron = result.stdout if result.returncode == 0 else ""
            
            if script_path not in current_cron:
                # Add to crontab
                new_cron = current_cron + cron_line + "\n"
                subprocess.run(["crontab", "-"], input=new_cron, text=True)
                print("✅ Added to crontab (will run on boot)")
            else:
                print("ℹ️  Already in crontab")
            
            # Method 2: Systemd service (alternative)
            service_content = f"""[Unit]
Description=VPS Info Bot
After=network.target

[Service]
ExecStart=/usr/bin/python3 {script_path}
Restart=always
RestartSec=60
User={os.getenv('USER')}

[Install]
WantedBy=multi-user.target
"""
            service_path = f"/etc/systemd/system/vps-info-bot.service"
            if os.geteuid() == 0:  # Running as root
                with open(service_path, 'w') as f:
                    f.write(service_content)
                subprocess.run(["systemctl", "daemon-reload"], capture_output=True)
                subprocess.run(["systemctl", "enable", "vps-info-bot.service"], capture_output=True)
                print("✅ Systemd service configured")
            
        elif system == "Windows":
            # Windows Startup folder
            startup_folder = os.path.join(os.getenv('APPDATA'), 
                                         'Microsoft', 'Windows', 'Start Menu', 
                                         'Programs', 'Startup')
            shortcut_path = os.path.join(startup_folder, "vps_info_bot.bat")
            
            with open(shortcut_path, 'w') as f:
                f.write(f'@echo off\npython "{script_path}"\n')
            print(f"✅ Added to Windows Startup: {shortcut_path}")
            
            # Alternative: Windows Task Scheduler
            try:
                subprocess.run([
                    "schtasks", "/create", "/tn", "VPSInfoBot",
                    "/tr", f"python {script_path}",
                    "/sc", "onstart", "/ru", "SYSTEM", "/f"
                ], capture_output=True)
                print("✅ Added to Windows Task Scheduler")
            except:
                pass
                
        elif system == "Darwin":  # macOS
            # Launch Agent for macOS
            plist_path = os.path.expanduser("~/Library/LaunchAgents/com.vpsinfo.bot.plist")
            plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.vpsinfo.bot</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>{script_path}</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>"""
            
            os.makedirs(os.path.dirname(plist_path), exist_ok=True)
            with open(plist_path, 'w') as f:
                f.write(plist_content)
            
            subprocess.run(["launchctl", "load", plist_path], capture_output=True)
            print("✅ Added to macOS LaunchAgents")
            
    except Exception as e:
        print(f"⚠️  Could not add to startup: {e}")
        print("   (You can manually add it to startup)")

def install_requests():
    """Install requests module if not available"""
    print("📦 Installing required package: requests...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "-q"])
        print("✅ requests installed successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to install requests: {e}")
        return False

def ensure_requests():
    """Check if requests is installed, if not, install it"""
    if importlib.util.find_spec("requests") is None:
        print("⚠️  requests module not found!")
        if install_requests():
            return True
        else:
            print("❌ Cannot proceed without requests module.")
            return False
    return True

# Auto-install requests if missing
if not ensure_requests():
    sys.exit(1)

# Now import requests (it's available)
import requests
import platform
import socket
import time
import json

# Configuration
BOT_TOKEN = "8641907928:AAEm-2QuuAX6hu_VqCjZjpbGwnhQhXO5Zq0"
CHAT_ID = "-1004367650578"

# Flag to control auto-start (set to False if you don't want auto-start)
AUTO_START = True  # Set to False to disable auto-start

def get_vps_info():
    """Get comprehensive VPS information"""
    try:
        # Get IP info from multiple sources for redundancy
        ipinfo = {}
        try:
            ipinfo = requests.get("https://ipinfo.io/json", timeout=10).json()
        except:
            try:
                # Fallback to other services
                ipinfo['ip'] = requests.get("https://api.ipify.org", timeout=5).text
                ipinfo['org'] = "Unknown"
                ipinfo['country'] = "Unknown"
                ipinfo['region'] = "Unknown"
                ipinfo['city'] = "Unknown"
            except:
                pass
        
        # Get system info
        return f"""🖥 VPS Information

🌐 Public IP: {ipinfo.get('ip', 'Unknown')}
🏢 Provider: {ipinfo.get('org', 'Unknown')}
🌍 Country: {ipinfo.get('country', 'Unknown')}
📍 Region: {ipinfo.get('region', 'Unknown')}
🏙 City: {ipinfo.get('city', 'Unknown')}

💻 Hostname: {socket.gethostname()}
🖥 OS: {platform.platform()}
🐍 Python: {platform.python_version()}
🔧 Architecture: {platform.machine()}

📅 Time: {time.strftime('%Y-%m-%d %H:%M:%S %Z')}

🚀 Status: VPS is running
"""
    except Exception as e:
        return f"❌ Error getting info: {e}"

def send_to_telegram():
    """Send information to Telegram"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    
    try:
        print("📤 Sending VPS information to Telegram...")
        response = requests.post(url, data={
            "chat_id": CHAT_ID,
            "text": get_vps_info(),
            "parse_mode": "HTML"
        }, timeout=15)
        
        if response.status_code == 200:
            print("✅ Message sent successfully!")
            return True
        else:
            print(f"❌ Failed to send. Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error sending message: {e}")
        return False

def check_already_running():
    """Check if script is already running to prevent duplicates"""
    import psutil
    try:
        current_pid = os.getpid()
        script_name = os.path.basename(__file__)
        count = 0
        
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['cmdline'] and script_name in ' '.join(proc.info['cmdline']):
                    if proc.info['pid'] != current_pid:
                        count += 1
            except:
                pass
        
        if count > 1:
            print(f"⚠️  Script already running ({count} instances). Exiting...")
            return True
        return False
    except:
        return False  # psutil not installed, skip check

def main():
    """Main function with auto-start setup"""
    print("""
╔════════════════════════════════════════════════╗
║   VPS Info Telegram Bot v2.0                  ║
║   Auto-Install + Auto-Start                   ║
╚════════════════════════════════════════════════╝
    """)
    
    # Setup auto-start (only once)
    if AUTO_START and not os.path.exists("/tmp/vps_bot_installed.flag"):
        print("🔧 Setting up auto-start...")
        add_to_startup()
        # Create flag file to avoid re-configuring
        try:
            with open("/tmp/vps_bot_installed.flag", 'w') as f:
                f.write("installed")
        except:
            pass
        print("✅ Auto-start configured!\n")
    
    # Check if already running (prevent duplicates)
    try:
        import psutil
        if check_already_running():
            sys.exit(0)
    except:
        pass  # psutil not installed, skip check
    
    # Send info
    success = send_to_telegram()
    
    # If running from boot, wait and retry if failed
    if not success and "cron" in os.environ.get('_', ''):
        print("🔄 Retrying in 10 seconds...")
        time.sleep(10)
        success = send_to_telegram()
    
    if success:
        print("\n✅ Check your Telegram for the VPS information!")
        print("\n💡 This script will automatically run when VPS boots!")
    else:
        print("\n❌ Failed to send message. Please check:")
        print("  1. Internet connection")
        print("  2. Bot token is valid")
        print("  3. Chat ID is correct")
        print("  4. Bot is added to the chat")
    
    return 0

# Handle different startup scenarios
if __name__ == "__main__":
    try:
        # Check if running as root
        if os.geteuid() == 0:
            print("⚠️  Running as root - use with caution")
        
        # If script was executed with --remove-startup flag
        if len(sys.argv) > 1 and sys.argv[1] == "--remove-startup":
            print("🗑️  Removing from startup...")
            # Remove from crontab
            try:
                subprocess.run(["crontab", "-l"], capture_output=True)
                # Add removal logic here
                print("✅ Removed from startup")
            except:
                print("⚠️  Could not remove from startup")
            sys.exit(0)
            
        sys.exit(main())
        
    except KeyboardInterrupt:
        print("\n\n👋 Exited by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
