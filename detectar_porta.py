#!/usr/bin/env python3
"""
Script para detectar a porta do Arduino quando conectado
"""
import serial.tools.list_ports
import time
import sys

def listar_portas_seriais():
    """Lista todas as portas seriais disponíveis com detalhes."""
    portas = serial.tools.list_ports.comports()
    return portas

def detectar_arduino():
    """Detecta portas que podem ser Arduino."""
    portas = listar_portas_seriais()
    portas_arduino = []
    
    for porta in portas:
        # Procurar por indicadores de Arduino
        descricao = (porta.description or '').lower()
        fabricante = (getattr(porta, 'manufacturer', None) or '').lower()
        vid_pid = f"{porta.vid:04x}:{porta.pid:04x}" if porta.vid and porta.pid else ""
        
        # IDs comuns de Arduino
        arduino_vids = [0x2341, 0x1A86, 0x0403, 0x10C4]  # Arduino, CH340, FTDI, CP210x
        
        is_arduino = any([
            'arduino' in descricao,
            'usb serial' in descricao,
            'ch340' in descricao,
            'cp210' in descricao,
            'ftdi' in descricao,
            'arduino' in fabricante,
            porta.vid in arduino_vids
        ])
        
        if is_arduino or porta.device.startswith(('/dev/ttyACM', '/dev/ttyUSB')):
            portas_arduino.append({
                'device': porta.device,
                'description': porta.description or 'N/A',
                'manufacturer': getattr(porta, 'manufacturer', None) or 'N/A',
                'vid_pid': vid_pid,
                'serial_number': getattr(porta, 'serial_number', None) or 'N/A'
            })
    
    return portas_arduino

def monitorar_conexoes():
    """Monitora conexões/desconexões de dispositivos."""
    print("🔍 Monitor de Porta Arduino")
    print("=" * 50)
    print("Conecte seu Arduino agora...\n")
    
    portas_anteriores = set()
    
    try:
        while True:
            portas_atuais = {p.device for p in listar_portas_seriais()}
            
            # Detectar novas conexões
            novas_portas = portas_atuais - portas_anteriores
            if novas_portas:
                print(f"🔌 Nova(s) porta(s) detectada(s): {', '.join(novas_portas)}")
                
                # Verificar se é Arduino
                arduinos = detectar_arduino()
                for arduino in arduinos:
                    if arduino['device'] in novas_portas:
                        print(f"✅ ARDUINO DETECTADO!")
                        print(f"   Porta: {arduino['device']}")
                        print(f"   Descrição: {arduino['description']}")
                        print(f"   Fabricante: {arduino['manufacturer']}")
                        print(f"   VID:PID: {arduino['vid_pid']}")
                        print(f"\n💡 Use esta porta no seu código: PORTA = '{arduino['device']}'")
                        return arduino['device']
            
            # Detectar desconexões
            portas_removidas = portas_anteriores - portas_atuais
            if portas_removidas:
                print(f"🔌 Porta(s) desconectada(s): {', '.join(portas_removidas)}")
            
            portas_anteriores = portas_atuais
            time.sleep(1)  # Verificar a cada segundo
            
    except KeyboardInterrupt:
        print("\n🛑 Monitoramento interrompido")
        return None

def main():
    print("🔍 Detector de Porta Arduino")
    print("=" * 40)
    
    # Primeiro, listar portas atuais
    print("\n📋 Portas seriais atuais:")
    portas = listar_portas_seriais()
    if portas:
        for porta in portas:
            print(f"  {porta.device} - {porta.description}")
    else:
        print("  Nenhuma porta serial encontrada")
    
    # Verificar se já tem Arduino conectado
    print("\n🔍 Procurando Arduino nas portas existentes:")
    arduinos = detectar_arduino()
    if arduinos:
        print("✅ Arduino(s) encontrado(s):")
        for arduino in arduinos:
            print(f"   Porta: {arduino['device']}")
            print(f"   Descrição: {arduino['description']}")
            print(f"   Fabricante: {arduino['manufacturer']}")
            print(f"   VID:PID: {arduino['vid_pid']}")
            print(f"\n💡 Use esta porta: PORTA = '{arduino['device']}'")
        return
    else:
        print("❌ Nenhum Arduino detectado nas portas atuais")
    
    # Se não encontrou, monitorar por novas conexões
    print("\n" + "="*50)
    resposta = input("Deseja monitorar por novas conexões? (s/n): ").lower()
    if resposta == 's':
        monitorar_conexoes()

if __name__ == "__main__":
    main()