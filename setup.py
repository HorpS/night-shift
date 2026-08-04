from setuptools import setup


setup(
    name="night-shift-scheduler",
    version="1.0.0",
    description="Create fair online and sleep rotations for night shifts.",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    py_modules=["shift_schedule"],
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "night-shift=shift_schedule:main",
        ],
    },
)
