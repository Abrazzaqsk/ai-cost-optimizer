# Troubleshooting Guide

## Common Errors and Solutions

### ❌ Error 1: "ModuleNotFoundError: No module named 'flask'"

**Error Message:**
```
ModuleNotFoundError: No module named 'flask'
```

**Solution:**
```bash
# Install missing dependencies
pip install flask flask-cors requests

# If you get permission errors, try:
pip install --user flask flask-cors requests

# Or use a virtual environment (recommended):
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install flask flask-cors requests
```

---

### ❌ Error 2: "python: command not found"

**Error Message:**
```
bash: python: command not found
```

**Solution:**
```bash
# Try python3 instead
python3 --version

# If that works, use:
python3 ai_cost_optimizer.py
python3 quick_start.py

# Or create an alias:
alias python=python3
```

---

### ❌ Error 3: Python version too old

**Error Message:**
```
Error: Python 3.8 or higher is required
Current version: 3.7.x
```

**Solution:**
1. **Download latest Python:**
   - Visit: https://www.python.org/downloads/
   - Download Python 3.11 or 3.12
   - Install it

2. **Verify installation:**
   ```bash
   python --version
   # Should show 3.8 or higher
   ```

3. **If you have multiple Python versions:**
   ```bash
   # Use specific version
   python3.11 quick_start.py
   ```

---

### ❌ Error 4: "error: externally-managed-environment"

**Error Message:**
```
error: externally-managed-environment

× This environment is externally managed
```

**Solution (Choose one):**

**Option 1: Use Virtual Environment (RECOMMENDED)**
```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Mac/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Your prompt will now show (venv)
```

**Option 2: Use --break-system-packages (Not recommended)**
```bash
pip install flask flask-cors requests --break-system-packages
```

**Option 3: Use pipx**
```bash
# Install pipx first
python -m pip install --user pipx

# Then install packages
pipx install flask
```

---

### ❌ Error 5: "Permission denied" when creating databases

**Error Message:**
```
PermissionError: [Errno 13] Permission denied: 'ai_costs.db'
```

**Solution:**

**Option 1: Run from a directory you own**
```bash
# Go to your home directory
cd ~

# Create a project folder
mkdir ai-optimizer
cd ai-optimizer

# Copy files here and run
python quick_start.py
```

**Option 2: Change database paths**
```python
from ai_cost_optimizer import AIAPIOptimizer

optimizer = AIAPIOptimizer()
optimizer.cache.db_path = "/tmp/ai_cache.db"
optimizer.tracker.db_path = "/tmp/ai_costs.db"
```

**Option 3: Fix permissions**
```bash
# Give write permissions to current directory
chmod 755 .
```

---

### ❌ Error 6: "Address already in use: Port 5000"

**Error Message:**
```
OSError: [Errno 48] Address already in use
```

**Solution:**

**Option 1: Use different port**
```python
# Edit app.py, change the last line to:
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)  # Changed from 5000
```

**Option 2: Kill process on port 5000**
```bash
# On Mac/Linux:
lsof -ti:5000 | xargs kill -9

# On Windows:
netstat -ano | findstr :5000
taskkill /PID <PID_NUMBER> /F
```

**Option 3: Find what's using port 5000**
```bash
# Mac/Linux:
lsof -i :5000

# Windows:
netstat -ano | findstr :5000
```

---

### ❌ Error 7: "ImportError: cannot import name 'AIAPIOptimizer'"

**Error Message:**
```
ImportError: cannot import name 'AIAPIOptimizer' from 'ai_cost_optimizer'
```

**Solution:**

**Check 1: Are you in the right directory?**
```bash
# Make sure ai_cost_optimizer.py exists
ls -la ai_cost_optimizer.py

# If not found, navigate to correct directory
cd /path/to/ai-api-cost-optimizer
```

**Check 2: Python path issue**
```bash
# Add current directory to Python path
export PYTHONPATH="${PYTHONPATH}:."

# Or run with python -m
python -m ai_cost_optimizer
```

**Check 3: File naming**
```bash
# Make sure the file is named correctly
# Should be: ai_cost_optimizer.py
# Not: ai-cost-optimizer.py or aicostoptimizer.py
```

---

### ❌ Error 8: "sqlite3.OperationalError: database is locked"

**Error Message:**
```
sqlite3.OperationalError: database is locked
```

**Solution:**

**Option 1: Close other instances**
```bash
# Make sure no other Python scripts are running
ps aux | grep python
kill <PID>
```

**Option 2: Wait a moment**
```python
# SQLite locks are usually brief
# Just try again in a few seconds
```

**Option 3: Use separate databases**
```python
# For concurrent usage, use different database files
optimizer1 = AIAPIOptimizer()
optimizer1.cache.db_path = "cache1.db"

optimizer2 = AIAPIOptimizer()
optimizer2.cache.db_path = "cache2.db"
```

---

### ❌ Error 9: "FileNotFoundError: requirements.txt"

**Error Message:**
```
FileNotFoundError: [Errno 2] No such file or directory: 'requirements.txt'
```

**Solution:**

**Option 1: Navigate to project directory**
```bash
cd /path/to/ai-api-cost-optimizer
ls requirements.txt  # Verify it's there
pip install -r requirements.txt
```

**Option 2: Install manually**
```bash
pip install flask flask-cors requests
```

**Option 3: Create requirements.txt**
```bash
cat > requirements.txt << EOF
flask>=3.0.0
flask-cors>=4.0.0
requests>=2.31.0
EOF

pip install -r requirements.txt
```

---

### ❌ Error 10: Running but no output

**Symptoms:**
- Script runs but nothing happens
- No error messages
- No databases created

**Solution:**

**Check 1: Run with explicit Python**
```bash
python -u ai_cost_optimizer.py
# The -u flag forces unbuffered output
```

**Check 2: Check if it's actually running**
```bash
# In one terminal:
python ai_cost_optimizer.py

# In another terminal:
ps aux | grep ai_cost_optimizer
# Should see a running process
```

**Check 3: Try the quick_start script instead**
```bash
python quick_start.py
# This has more verbose output
```

---

## Platform-Specific Issues

### Windows

**Issue: Scripts don't run**
```bash
# Windows may need:
python -m ai_cost_optimizer

# Or:
py ai_cost_optimizer.py
```

**Issue: Path separators**
```python
# Use forward slashes or raw strings
db_path = "C:/data/costs.db"
# Or
db_path = r"C:\data\costs.db"
```

### Mac

**Issue: Multiple Python installations**
```bash
# Mac often has Python 2.7 and 3.x
# Always use:
python3 ai_cost_optimizer.py
python3 -m pip install flask
```

**Issue: Port 5000 used by AirPlay**
```bash
# Disable AirPlay Receiver in System Preferences
# Or use different port (see Error 6)
```

### Linux

**Issue: pip not found**
```bash
# Install pip
sudo apt-get install python3-pip  # Debian/Ubuntu
sudo yum install python3-pip       # CentOS/RHEL
```

---

## Verification Checklist

Run these commands to verify everything works:

```bash
# 1. Check Python version
python --version
# Expected: Python 3.8 or higher

# 2. Check dependencies
python -c "import flask; print('Flask OK')"
python -c "import flask_cors; print('Flask-CORS OK')"
python -c "import requests; print('Requests OK')"

# 3. Check import
python -c "from ai_cost_optimizer import AIAPIOptimizer; print('Import OK')"

# 4. Run quick start
python quick_start.py
# Expected: See demo output and report

# 5. Check databases created
ls -la *.db
# Expected: ai_costs.db and ai_cache.db
```

---

## Still Having Issues?

### 1. Enable Debug Mode

```python
# Add to top of your script
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 2. Check System Info

```bash
# Run this and share output if asking for help
python --version
pip --version
pip list | grep -E "flask|requests"
uname -a  # Mac/Linux
ver  # Windows
```

### 3. Minimal Test

```python
# Create test.py with minimal code:
from ai_cost_optimizer import AIAPIOptimizer

print("Creating optimizer...")
optimizer = AIAPIOptimizer()
print("✓ Success!")

print("Processing request...")
result = optimizer.process_request("test", "gpt-4-turbo", 10, 20)
print(f"✓ Cost: ${result['cost']:.4f}")
```

### 4. Clean Reinstall

```bash
# Remove everything
rm -rf venv
rm -f *.db
rm -rf __pycache__

# Start fresh
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python quick_start.py
```

---

## Getting Help

If none of these solutions work:

1. **Check existing issues**: Look for similar problems
2. **Gather info**: Python version, OS, error message
3. **Create minimal example**: Shortest code that reproduces error
4. **Open an issue**: Include all details

**When asking for help, include:**
- Full error message
- Python version (`python --version`)
- Operating system
- What you tried
- Full command you ran

---

## Success Indicators

You'll know everything works when:

✅ `python quick_start.py` runs without errors
✅ You see "✓ Demo completed successfully!"
✅ Two .db files are created
✅ You can run `python app.py` and access http://localhost:5000
✅ Import works: `from ai_cost_optimizer import AIAPIOptimizer`

---

## Quick Reference

| Problem | Quick Fix |
|---------|-----------|
| Missing module | `pip install flask flask-cors requests` |
| Permission denied | Use virtual environment or change db path |
| Port in use | Change port in app.py or kill process |
| Import error | Check you're in correct directory |
| Database locked | Close other instances |
| Old Python | Upgrade to 3.8+ from python.org |

---

**Most common solution: Use a virtual environment!**

```bash
python -m venv venv
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
pip install -r requirements.txt
python quick_start.py
```

This solves 80% of issues!
