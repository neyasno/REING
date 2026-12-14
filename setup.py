from setuptools import setup

setup(
    name='t',
    version='2.0.0',
    author='Steve Losh',
    author_email='steve@stevelosh.com',
    url='https://hg.stevelosh.com/t',
    py_modules=['t'],
    packages=['t_core'],
    python_requires='>=3.9',
    entry_points={
        'console_scripts': [
            't = t:_main',
        ],
    },
)
