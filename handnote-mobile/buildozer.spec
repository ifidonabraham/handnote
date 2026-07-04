[app]
# App metadata
title = HandNote
package.name = handnote
package.domain = org.example
version = 0.1

# Source: this assumes your app entrypoint is src/main.py
source.dir = src
source.include_patterns = data/*, data/**, *.txt, *.kv

# Python entry point (default is main.py)
#entrypoint = main.py

# Requirements -- remove vosk if you don't want it in the APK (it increases size)
requirements = python3,kivy==2.3.0,nltk,wordfreq,plyer

# Presplash / icon: optional
#icon.filename = %(source.dir)s/data/icon.png

# Orientation and fullscreen
orientation = portrait
fullscreen = 0

# Android specific
android.api = 33
android.minapi = 21
android.arch = armeabi-v7a, arm64-v8a
p4a.bootstrap = sdl2

# Permissions for microphone + storage + internet
android.permissions = INTERNET, RECORD_AUDIO, READ_EXTERNAL_STORAGE, WRITE_EXTERNAL_STORAGE

# Include additional files (data, pre-downloaded nltk corpora if you bundle them)
# Put your pre-downloaded nltk_data under src/data/nltk_data and include it
# so the app can use WordNet offline.

# Packaging options
android.debug = 1

[buildozer]
log_level = 2
warn_on_root = 1