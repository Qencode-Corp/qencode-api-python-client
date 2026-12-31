"""A setuptools based setup module.
"""

from setuptools import setup
from os import path

here = path.abspath(path.dirname(__file__))

with open('LONG_DESCRIPTION.md') as f:
    long_description = f.read()

setup(
    name='qencode',
    version='1.0.5',
    description="Client library for main features and functionality of Qencode for Python v2.x.",
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/Qencode-Corp/qencode-api-python-client',
    # url=here,
    author='Qencode Developer',
    author_email='team@qencode.com',
    license='MIT',
    classifiers=[
        'Development Status :: 5 - Production/Stable',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Build Tools',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 2.7',
    ],
    keywords='qencode, qencode.com, cloud.qencode.com',
    packages=['qencode', 'qencode.drm'],
    package_data={'qencode.drm': ['keys/*.pem']},
    install_requires=['requests', 'tuspy<1'],
    # Needed only for BuyDRM: pip install qencode[buydrm]
    # Later versions do not run on Python 2.7, although pip offers them
    extras_require={'buydrm': ['lxml<5', 'signxml<2.10']},
)
