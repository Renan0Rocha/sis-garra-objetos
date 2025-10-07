import serial
import time

# Porta serial do Arduino no Linux
PORTA = '/dev/ttyACM0'
arduino = serial.Serial(PORTA, 115200, timeout=1)
time.sleep(2)  # aguarda inicialização

# Dicionário para rastrear posições atuais dos servos
posicoes_atuais = {
    3: 120,   # garra - posição inicial estimada
    5: 90,    # base - posição central
    8: 60,    # antebraco - posição inicial estimada  
    10: 120   # braco - posição inicial estimada
}

def resetar_rastreamento():
    """Reseta o rastreamento para as posições padrão conhecidas."""
    posicoes_atuais[3] = 120   # garra
    posicoes_atuais[5] = 90    # base 
    posicoes_atuais[8] = 60    # antebraco
    posicoes_atuais[10] = 120  # braco

def calibracao_inicial_real():
    """Calibração real que lida com posições físicas desconhecidas do Arduino."""
    print("🔧 Calibração inicial do hardware...")
    
    # Enviar posições gradualmente para evitar saltos, independente da posição atual
    # Primeiro, definir velocidades muito lentas para movimentos seguros
    
    # Movimento muito gradual para cada servo, assumindo posição desconhecida
    print("   Movendo base suavemente...")
    for pos in range(0, 91, 2):  # 0 a 90 em passos de 2 graus
        arduino.write(f"5:{pos}\n".encode())
        time.sleep(0.05)
    
    time.sleep(0.3)
    
    print("   Movendo braço suavemente...")
    for pos in range(90, 121, 2):  # 90 a 120 em passos de 2 graus
        arduino.write(f"10:{pos}\n".encode())
        time.sleep(0.05)
    
    time.sleep(0.3)
    
    print("   Movendo antebraço suavemente...")
    for pos in range(90, 59, -2):  # 90 a 60 em passos de 2 graus (descendo)
        arduino.write(f"8:{pos}\n".encode())
        time.sleep(0.05)
    
    time.sleep(0.3)
    
    print("   Posicionando garra suavemente...")
    for pos in range(100, 121, 2):  # 100 a 120 em passos de 2 graus
        arduino.write(f"3:{pos}\n".encode())
        time.sleep(0.05)
    
    time.sleep(0.5)
    print("✅ Calibração inicial concluída!")
    
    # Agora definir as posições conhecidas no rastreamento
    resetar_rastreamento()

def inicializar_posicoes():
    """Define as posições atuais sem movimento, apenas sincronizando o controle."""
    print("🔧 Sincronizando posições...")
    # Envia as posições atuais estimadas suavemente para sincronizar
    for pin, pos in posicoes_atuais.items():
        arduino.write(f"{pin}:{pos}\n".encode())
        time.sleep(0.1)  # Pequena pausa entre comandos
    time.sleep(0.5)  # Pausa para estabilizar

def move_servo_safe(pin, target, step_delay=0.02):
    """Move servo da posição atual para target de forma suave."""
    current = posicoes_atuais.get(pin, target)  # Se não souber a posição, assume target
    
    # Debug para verificar movimentos inconsistentes
    if abs(current - target) > 90:  # Se a diferença for muito grande, usar posição intermediária
        intermediate = (current + target) // 2
        move_servo(pin, current, intermediate, step_delay)
        move_servo(pin, intermediate, target, step_delay)
    else:
        move_servo(pin, current, target, step_delay)
    
    posicoes_atuais[pin] = target  # Atualiza posição atual

def move_servo(pin, start, end, step_delay=0.02):
    """Move suavemente de start a end, 1 grau por vez."""
    passo = 1 if end > start else -1
    for ang in range(start, end + passo, passo):
        arduino.write(f"{pin}:{ang}\n".encode())
        time.sleep(step_delay)

def pegar_objeto():
    print("1. Pegando objeto...")
    # Garantir que parte sempre da mesma posição base
    move_servo_safe(3, 120)     # garra na posição padrão primeiro
    time.sleep(0.2)
    move_servo_safe(5, 180)     # base para posição de pegar
    time.sleep(0.3)
    
    # Garra desce mais para pegar objetos menores/mais baixos
    posicao_braco = 15  # Mais baixo que antes (era 25)
    print("   Descendo garra para pegar objeto...")
    
    move_servo_safe(10, posicao_braco)     # braco desce mais
    time.sleep(0.3) 
    move_servo_safe(3, 140)     # garra fecha
    time.sleep(0.5)  # Pausa para garantir que pegou
    # Movimento suave de volta - sem salto brusco
    move_servo_safe(10, 90)     # braco sobe gradualmente primeiro
    time.sleep(0.3)
    move_servo_safe(10, 120)    # braco termina de subir

def colocar_na_esteira():
    print("2. Colocando na esteira...")
    move_servo_safe(8, 130)     # antebraco estende
    time.sleep(0.3)
    move_servo_safe(5, 90)      # base volta ao centro  
    time.sleep(0.3)
    # Esperar na posição da esteira
    time.sleep(5)
    move_servo_safe(5, 0)       # base para posição da esteira
    time.sleep(0.3)
    
    # Garra desce mais para colocar objetos na esteira
    posicao_braco = 37  # Mais baixo que antes (era 47)
    print("   Descendo garra para colocar na esteira...")
    
    move_servo_safe(10, posicao_braco)     # braco desce mais
    time.sleep(0.3)
    move_servo_safe(3, 120)     # garra solta o objeto
    time.sleep(0.3)
    move_servo_safe(10, 80)     # braco sobe um pouco antes de voltar

def voltar_posicao_inicial(calibracao=False):
    if calibracao:
        print("🔄 Calibrando posição inicial...")
        delay = 0.04  # Movimento mais controlado para calibração
        # Movimentos de calibração seguros - sem saltos bruscos
        move_servo_safe(5, 90, delay)       # base para centro
        time.sleep(0.3)
        move_servo_safe(10, 120, delay)     # braco para posição padrão
        time.sleep(0.3)  
        move_servo_safe(8, 60, delay)       # antebraco para posição padrão
        time.sleep(0.3)
        move_servo_safe(3, 120, delay)      # garra para posição neutra
    else:
        print("3. Posicao Padrao...")
        delay = 0.02  # Velocidade normal
        # Movimento suave para posição inicial - SEMPRE resetar todas as posições
        move_servo_safe(3, 120, delay)      # garra primeiro para posição padrão
        time.sleep(0.2)
        move_servo_safe(5, 90, delay)       # base para centro
        time.sleep(0.2)
        move_servo_safe(10, 120, delay)     # braco para posição padrão
        time.sleep(0.2)
        move_servo_safe(8, 60, delay)       # antebraco para posição padrão
        
        # Forçar reset do rastreamento para posições conhecidas
        resetar_rastreamento()



# --- Execução ---
calibracao_inicial_real()  # Calibração real que lida com posições físicas desconhecidas

print("🔄 Executando operação única...")
print("   Pressione Ctrl+C para parar")

try:
    print("\n--- OPERAÇÃO ÚNICA ---")
    
    pegar_objeto()        # Pegar objeto sem parâmetro de ciclo
    colocar_na_esteira()  # Colocar na esteira sem parâmetro de ciclo
    voltar_posicao_inicial()   # Retorno normal que reseta tudo
    
    print("✅ Operação concluída!")
    print("🔄 Retornando à posição inicial...")
    voltar_posicao_inicial()
    
except KeyboardInterrupt:
    print("\n\n🛑 Operação interrompida pelo usuário")
    print("🔄 Retornando à posição inicial...")
    voltar_posicao_inicial()
    print("Sequência finalizada!")

arduino.close()
