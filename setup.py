"""Setup configuration for public_cam_optimization package."""
from setuptools import setup, find_packages

setup(
    name="public_cam_optimization",
    version="1.0.0",
    description="Marketing campaign budget optimization tool",
    packages=find_packages(),
    install_requires=[
        "streamlit>=1.0",
        "pandas>=1.3",
        "pulp>=2.6",
        "openpyxl>=3.0",
    ],
    python_requires=">=3.8",
    author="Your Name",
    author_email="your.email@example.com",
)
