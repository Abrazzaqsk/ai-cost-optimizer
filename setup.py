"""
Setup file for AI API Cost Optimizer
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="ai-api-cost-optimizer",
    version="1.0.0",
    author="AI Cost Optimizer Team",
    author_email="team@example.com",
    description="Monitor, cache, and optimize AI API costs in real-time",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/dinesh-k-elumalai/ai-api-cost-optimizer",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-cov>=4.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "ai-cost-optimizer=ai_cost_optimizer.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
