from setuptools import setup, find_packages

setup(
    name="palette-gen",
    version="1.0.0",
    description="Generate harmonious color palettes from any seed color",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="miasus-agentic",
    url="https://github.com/miasus-agentic/palette-gen",
    py_modules=["palette_gen"],
    entry_points={
        "console_scripts": [
            "palette-gen=palette_gen:main",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Designers",
        "Topic :: Multimedia :: Graphics",
        "Topic :: Utilities",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
    ],
    keywords="color palette generator design css tailwind harmony",
)
