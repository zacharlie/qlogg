#!/usr/bin/bash

# python3 for system bash, python for running within conda environment
commands=("python" "pip" "black" "flake8")

for cmd in "${commands[@]}"; do
    command -v "$cmd" >/dev/null 2>&1 || {
        echo "$cmd command not found!"
        exit 1
    }
done
