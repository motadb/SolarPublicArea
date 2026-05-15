#!/usr/bin/env python
"""
Quick Start Script - Testa e executa a aplicação
"""

import subprocess
import sys
import os
from pathlib import Path

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def get_python_executable():
    """Obter o caminho do executável Python do venv"""
    if sys.platform == "win32":
        return str(Path("venv/Scripts/python.exe").absolute())
    else:
        return str(Path("venv/bin/python").absolute())

def run_command(cmd, description, use_venv=True):
    """Executar comando e mostrar resultado"""
    print(f"🔄 {description}...")
    if use_venv:
        python_exe = get_python_executable()
        cmd = cmd.replace("python", python_exe)
    result = subprocess.run(cmd, shell=True, capture_output=False)
    return result.returncode == 0

def main():
    print_header("Solar Public Area - Quick Start")
    
    # Verificar se venv existe
    venv_path = Path("venv")
    if not venv_path.exists():
        print("❌ Virtual environment não encontrado!")
        print("Execute: python -m venv venv")
        sys.exit(1)
    
    print("✅ Virtual environment encontrado")
    
    # Adicionar diretório ao path para imports
    sys.path.insert(0, str(Path.cwd()))
    
    # Executar testes
    print_header("Executando Testes")
    
    python_exe = get_python_executable()
    if not run_command(
        f'"{python_exe}" -m pytest tests/ -v --tb=short',
        "Testes",
        use_venv=False
    ):
        print("⚠️ Alguns testes falharam!")
        response = input("Continuar mesmo assim? (s/n): ")
        if response.lower() != 's':
            sys.exit(1)
    
    print("\n✅ Testes completos!")
    
    # Iniciar app
    print_header("Iniciando Aplicação")
    
    print("🚀 App Flask iniciando...")
    print("📍 Abra no navegador: http://localhost:5000\n")
    print("💡 Pressione Ctrl+C para parar\n")
    
    try:
        subprocess.run(f'"{python_exe}" -m backend.app', shell=True)
    except KeyboardInterrupt:
        print("\n\n👋 App finalizado!")
        sys.exit(0)

if __name__ == '__main__':
    main()
