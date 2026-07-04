from setuptools import setup, find_packages

setup(
    name='handnote-mobile',
    version='0.1.0',
    description='A mobile note-taking application built with Kivy.',
    author='Your Name',
    author_email='your.email@example.com',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=[
        'kivy',
        'nltk',
        'wordfreq',
        'vosk',
        'pyaudio'
    ],
    classifiers=[
        'Programming Language :: Python :: 3',
        'Framework :: Kivy',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
)