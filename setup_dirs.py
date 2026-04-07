"""
Setup script to create directory structure.
Run this first: python setup_dirs.py
"""
import os

directories = ['models', 'database', 'agents', 'tools']

for dir_name in directories:
    os.makedirs(dir_name, exist_ok=True)
    init_file = os.path.join(dir_name, '__init__.py')
    if not os.path.exists(init_file):
        with open(init_file, 'w') as f:
            f.write(f'# {dir_name.capitalize()} package\n')

print("✓ Directory structure created!")
print("Created:", ', '.join(directories))
