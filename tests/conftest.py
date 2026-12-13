"""Hace importable la raiz del repositorio al correr pytest desde cualquier carpeta."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
