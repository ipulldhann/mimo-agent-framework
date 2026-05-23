from setuptools import setup, find_packages

setup(
    name="mimo-agent-framework",
    version="0.1.0",
    description="Lightweight autonomous agent framework powered by MiMo LLM",
    author="ipulldhann",
    python_requires=">=3.10",
    packages=find_packages(),
    install_requires=[
        "openai>=1.0.0",
        "click>=8.0.0",
        "rich>=13.0.0",
        "pyyaml>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "agent-framework=agent_framework.__main__:cli",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Programming Language :: Python :: 3",
    ],
)
