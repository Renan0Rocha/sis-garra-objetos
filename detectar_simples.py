#!/usr/bin/env python3
"""
Detector simples de porta Arduino
"""
import serial.tools.list_ports
import time

print("🔍 DETECTOR DE PORTA ARDUINO")
print("=" * 40)
print("\n1. Desconecte o Arduino se estiver conectado")
print("2. Pressione Enter quando estiver desconectado")
input("Pressione Enter para continuar...")

# Capturar portas sem Arduino
print("\n📋 Escaneando portas sem Arduino...")
portas_sem_arduino = {p.device for p in serial.tools.list_ports.comports()}
print(f"Encontradas {len(portas_sem_arduino)} portas")

print("\n3. Agora CONECTE o Arduino via USB")
print("4. Pressione Enter quando conectar")
input("Pressione Enter quando o Arduino estiver conectado...")

# Capturar portas com Arduino
print("\n📋 Escaneando portas com Arduino...")
portas_com_arduino = {p.device for p in serial.tools.list_ports.comports()}

# Encontrar a diferença
novas_portas = portas_com_arduino - portas_sem_arduino

if novas_portas:
    porta_arduino = list(novas_portas)[0]
    print(f"\n✅ ARDUINO ENCONTRADO!")
    print(f"🔌 Porta detectada: {porta_arduino}")
    print(f"\n💡 COPIE ESTA LINHA PARA SEU CÓDIGO:")
    print(f"PORTA = '{porta_arduino}'")
    
    # Verificar detalhes da porta
    for porta in serial.tools.list_ports.comports():
        if porta.device == porta_arduino:
            print(f"\n📝 Detalhes da porta:")
            print(f"   Descrição: {porta.description}")
            print(f"   Fabricante: {getattr(porta, 'manufacturer', 'N/A')}")
            break
else:
    print("\n❌ Nenhuma nova porta detectada")
    print("💡 Verifique se:")
    print("   - O Arduino está conectado corretamente")
    print("   - Os drivers estão instalados")
    print("   - O cabo USB funciona para dados (não apenas energia)")