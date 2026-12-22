# Gamepad x Voice Control

A lightweight Python desktop tool for Windows that uses a gamepad button to toggle offline voice dictation and execute tab, window, navigation, and app commands.

## Features

User Selectable Trigger: Press any button on your connected gamepad at startup to set it as the mic toggle button.
Push to Toggle Dictation: Press the bound button once to turn the mic on, speak a command, and press the same button again to turn the mic off and run it.
Offline Voice Recognition: Uses Vosk offline speech recognition with sounddevice so voice commands work locally without internet after the model is cached.
Automatic App Discovery: Scans all installed Windows apps automatically so 'open app' and 'close app' commands work without manually listing app paths.
Navigation & Window Controls: Supports 'new tab', 'open tab', 'close tab', 'reopen tab', 'next tab', 'switch tab', 'previous tab', 'first tab', 'last tab', 'tab one' to 'tab nine', 'new window', 'close window', 'switch window', 'minimize window', 'maximize window', 'refresh', 'back', 'forward', 'scroll up', and 'scroll down'.

## Usage

Install the packages using 'pip install -r requirements.txt' and run 'python main.py' with a gamepad connected.
