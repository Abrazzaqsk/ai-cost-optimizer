# Installation Guide

## Quick Start

```bash
# Clone or extract the repository
cd ai-api-cost-optimizer

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

## Package Structure

```
ai-api-cost-optimizer/
├── src/
│   └── ai_cost_optimizer/      # Main package
│       ├── __init__.py
│       └── optimizer_full.py    # Core optimizer code
├── sdk/                         # SDK for integration
│   ├── __init__.py
│   └── client.py
├── web/                         # Web dashboard
│   └── app.py
├── examples/                    # Example scripts
│   ├── demo.py
│   ├── real_world_example.py
│   └── integrations/
├── tests/                       # Unit tests
├── docs/                        # Documentation
│   ├── INTEGRATION_GUIDE.md
│   ├── VERIFICATION.md
│   ├── ERROR_FIXES_AND_IMPORT.md
│   └── article/
│       └── hackernoon_article.html
├── data/                        # Database storage
├── scripts/                     # Utility scripts
├── README.md
├── LICENSE
├── requirements.txt
├── setup.py
└── .gitignore
```

## Installation Methods

### Method 1: Pip Install (Recommended)

```bash
# From the project directory
pip install -e .

# Or for production
pip install .
```

### Method 2: Direct Import

```bash
# Add to your PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/path/to/ai-api-cost-optimizer/src"
```

### Method 3: Manual Setup

```python
# In your Python script
import sys
sys.path.insert(0, '/path/to/ai-api-cost-optimizer/src')

from ai_cost_optimizer import AIAPIOptimizer
```

## Verification

```bash
# Run the demo
python examples/demo.py

# Start the web dashboard
python web/app.py
# Visit http://localhost:5000

# Run tests (if available)
pytest tests/
```

## Dependencies

- Python 3.8+
- Flask 3.0+
- Flask-CORS 4.0+
- Requests 2.31+

See `requirements.txt` for complete list.

## Database Setup

The optimizer automatically creates SQLite databases on first run:
- `data/ai_costs.db` - Cost tracking
- `data/ai_cache.db` - Response caching

These can be configured in the code or via environment variables.

## Next Steps

1. Read `README.md` for feature overview
2. Check `docs/INTEGRATION_GUIDE.md` for integration examples
3. Review `docs/VERIFICATION.md` for testing
4. See `examples/` for usage patterns

## Troubleshooting

### Import Errors

```python
# Make sure you're in the right directory
cd ai-api-cost-optimizer

# Reinstall
pip install -e . --force-reinstall
```

### Database Errors

```bash
# Check database permissions
chmod 755 data/
chmod 644 data/*.db

# Reset databases
rm data/*.db
python -c "from ai_cost_optimizer import AIAPIOptimizer; AIAPIOptimizer()"
```

### Port Already in Use

```bash
# Change port in web/app.py
# Line: app.run(port=5001)  # Change from 5000 to 5001
```

## Support

For issues or questions, see `docs/VERIFICATION.md` or check the integration guide.
