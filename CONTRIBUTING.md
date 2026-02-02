# Contributing to AI API Cost Optimizer

Thank you for your interest in contributing! 🎉

## How to Contribute

### Reporting Issues

If you find a bug or have a feature request:

1. **Check existing issues** to avoid duplicates
2. **Create a new issue** with:
   - Clear description
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - Your environment (Python version, OS)

### Submitting Changes

1. **Fork the repository**
2. **Create a branch** for your feature/fix
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
   - Write clean, documented code
   - Follow existing code style
   - Add tests if applicable
4. **Test your changes**
   ```bash
   python quick_start.py
   python -m pytest tests/
   ```
5. **Commit your changes**
   ```bash
   git commit -m "Add: brief description of changes"
   ```
6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```
7. **Open a Pull Request**
   - Describe what you changed and why
   - Reference any related issues

## Development Setup

```bash
# Clone the repository
git clone https://github.com/dinesh-k-elumalai/ai-cost-optimizer.git
cd ai-cost-optimizer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests
python quick_start.py
```

## Code Style

- Use **Python 3.8+** features
- Follow **PEP 8** style guide
- Write **docstrings** for functions and classes
- Add **type hints** where helpful
- Keep functions **focused and small**

## Testing

- Test your changes with `quick_start.py`
- Add unit tests for new features
- Ensure existing tests still pass

## Documentation

- Update `README.md` if adding features
- Add docstrings to new functions
- Update `docs/` if changing integrations
- Keep `CHANGELOG.md` updated

## Areas We Need Help

- 🐛 **Bug fixes** - Check open issues
- ✨ **New features** - Model providers, caching strategies
- 📖 **Documentation** - Improvements, translations
- 🧪 **Testing** - More test coverage
- 🎨 **UI/UX** - Dashboard improvements
- 📊 **Performance** - Optimization opportunities

## Questions?

- Open an issue for questions
- Tag with `question` label
- We're here to help!

## Code of Conduct

Be respectful, inclusive, and constructive. We're all here to learn and improve.

---

**Thank you for contributing!** 🙏
