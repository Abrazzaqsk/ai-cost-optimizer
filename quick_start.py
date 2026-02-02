#!/usr/bin/env python3
"""
Quick Start Script for AI API Cost Optimizer
Checks dependencies and runs the demo
"""

import sys
import os
import subprocess

# Add the src directory to Python path so we can import the module
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
if os.path.exists(src_dir):
    sys.path.insert(0, src_dir)

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        print("\n💡 Please upgrade Python:")
        print("   - Download from: https://www.python.org/downloads/")
        return False
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    return True

def check_dependencies():
    """Check if required packages are installed"""
    required = {
        'flask': 'Flask',
        'flask_cors': 'Flask-CORS',
        'requests': 'requests'
    }
    
    missing = []
    
    for module, package in required.items():
        try:
            __import__(module)
            print(f"✓ {package} installed")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} not found")
    
    if missing:
        print(f"\n❌ Missing dependencies: {', '.join(missing)}")
        print("\n💡 Install them with:")
        packages = ' '.join(m.lower().replace('-', '_') for m in missing)
        print(f"   pip install {packages}")
        print("\n   Or install all at once:")
        print("   pip install -r requirements.txt")
        return False
    
    return True

def run_demo():
    """Run the demo script"""
    print("\n" + "="*60)
    print("Running AI Cost Optimizer Demo...")
    print("="*60 + "\n")
    
    try:
        from ai_cost_optimizer import AIAPIOptimizer
        
        # Run the demo
        optimizer = AIAPIOptimizer()
        
        print("Simulating API calls...\n")
        
        test_calls = [
            ("Write a poem about coding", "gpt-4-turbo", 50, 200),
            ("Summarize this article", "claude-sonnet-4", 1000, 150),
            ("Write a poem about coding", "gpt-4-turbo", 50, 200),  # Duplicate
            ("Debug this Python function", "claude-opus-4", 500, 300),
            ("Translate to Spanish", "gpt-3.5-turbo", 100, 120),
            ("Classify this email", "claude-haiku-4", 200, 50),
        ]
        
        for prompt, model, input_tokens, output_tokens in test_calls:
            result = optimizer.process_request(prompt, model, input_tokens, output_tokens)
            print(f"Prompt: {prompt[:40]}...")
            print(f"Model: {model}")
            print(f"Cost: ${result['cost']:.4f}")
            print(f"Cache Hit: {result['cache_hit']}")
            if result['alternatives']:
                print(f"Alternative: {result['alternatives'][0]['model']} "
                      f"({result['alternatives'][0]['cost_savings']:.0f}% savings)")
            print()
        
        # Print report
        print("\n" + optimizer.get_optimization_report())
        
        print("\n" + "="*60)
        print("✓ Demo completed successfully!")
        print("="*60)
        
        print("\n💡 Next steps:")
        print("   1. Check the generated databases:")
        print("      - ai_costs.db (cost tracking)")
        print("      - ai_cache.db (response caching)")
        print("\n   2. Start the web dashboard:")
        print("      python app.py")
        print("      Then visit: http://localhost:5000")
        print("\n   3. Read the integration guide:")
        print("      See INTEGRATION_GUIDE.md for examples")
        
    except Exception as e:
        print(f"\n❌ Error running demo: {e}")
        print("\n💡 Troubleshooting:")
        print("   1. Make sure you're in the ai-api-cost-optimizer directory")
        print("   2. Check if the src/ directory exists:")
        print("      ls src/ai_cost_optimizer/")
        print("   3. Try running the simple demo instead:")
        print("      python simple_demo.py")
        print("   4. Check the full error:")
        import traceback
        print("\n   Full error details:")
        traceback.print_exc()
        print("\n   5. See docs/TROUBLESHOOTING.md for more help")
        return False
    
    return True

def main():
    """Main function"""
    print("="*60)
    print("AI API Cost Optimizer - Quick Start")
    print("="*60 + "\n")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    print()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    print()
    
    # Run demo
    if not run_demo():
        sys.exit(1)

if __name__ == "__main__":
    main()
