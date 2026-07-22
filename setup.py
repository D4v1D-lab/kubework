from setuptools import setup, find_packages

setup(
    name="kubework",
    version="0.1.0",
    description="Azure validation infrastructure tool",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "azure-identity>=1.12",
        "azure-mgmt-storage>=21.0",
        "azure-keyvault-secrets>=4.7",
        "kubernetes>=30.0",
        "pyyaml>=6.0",
        "rich>=13.0",
    ],
    extras_require={
        "dev": ["pytest>=7.0", "ruff>=0.1"],
    },
)
