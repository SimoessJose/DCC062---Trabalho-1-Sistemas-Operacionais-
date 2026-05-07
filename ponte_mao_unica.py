import threading
import time
import random

# ==========================================
# VERSÃO COM FALHA (Colisões na ponte)
# ==========================================
carros_na_ponte_inseguro = []

def carro_inseguro(id_carro, sentido):
    global carros_na_ponte_inseguro
    
    print(f"[INSEGURO] Carro {id_carro} (Sentido {sentido}) ENTROU na ponte.")
    carros_na_ponte_inseguro.append(sentido)
    
    # Tempo atravessando (abre uma janela para a condição de corrida)
    time.sleep(0.02) 
    
    # Verifica se há carros de ambos os sentidos na ponte simultaneamente
    if "A" in carros_na_ponte_inseguro and "B" in carros_na_ponte_inseguro:
        print(f"[ERRO CRÍTICO] Colisão frontal! Carro {id_carro} (Sentido {sentido}) bateu!")
        
    carros_na_ponte_inseguro.remove(sentido)
    print(f"[INSEGURO] Carro {id_carro} (Sentido {sentido}) SAIU da ponte.")


# ==========================================
# VERSÃO CORRIGIDA (Controle de fluxo e Anti-Inanição)
# ==========================================
ponte_lock = threading.Lock()
condicao = threading.Condition(ponte_lock)

sentido_atual = None
carros_na_ponte = 0
esperando = {"A": 0, "B": 0}

# Variáveis para impedir inanição (Starvation)
carros_passaram_turno = 0
MAX_POR_TURNO = 2 # Permite no máximo 2 carros seguidos se houver fila do outro lado

def carro_seguro(id_carro, sentido):
    global sentido_atual, carros_na_ponte, esperando, carros_passaram_turno
    
    sentido_oposto = "B" if sentido == "A" else "A"
    
    with condicao:
        esperando[sentido] += 1
        
        # Bloqueia se:
        # 1. A ponte está sendo usada pelo sentido oposto
        # 2. OU (A ponte é do nosso sentido, mas já estouramos a cota do turno E o outro lado está esperando)
        while (sentido_atual is not None and sentido_atual != sentido) or \
              (sentido_atual == sentido and carros_passaram_turno >= MAX_POR_TURNO and esperando[sentido_oposto] > 0):
            condicao.wait()
            
        esperando[sentido] -= 1
        
        # Registra a entrada na ponte
        if sentido_atual != sentido:
            sentido_atual = sentido
            carros_passaram_turno = 0 # Reseta o contador do turno
            
        carros_na_ponte += 1
        carros_passaram_turno += 1
        print(f"[SEGURO] Carro {id_carro} (Sentido {sentido}) ENTROU. (Carro {carros_passaram_turno} deste turno)")
        
    # Zona sem lock: permite que outros do MESMO sentido entrem enquanto este atravessa
    time.sleep(0.05) 
    
    with condicao:
        carros_na_ponte -= 1
        print(f"[SEGURO] Carro {id_carro} (Sentido {sentido}) SAIU.")
        
        # Se for o último carro a sair, decide o futuro da ponte
        if carros_na_ponte == 0:
            # Se estourou a cota e tem carro do outro lado, forçamos a passagem de turno
            if carros_passaram_turno >= MAX_POR_TURNO and esperando[sentido_oposto] > 0:
                print(f"[SISTEMA] Turno do sentido {sentido} acabou. Forçando inversão para {sentido_oposto}!")
                sentido_atual = sentido_oposto
                carros_passaram_turno = 0
            # Se não tem ninguém esperando no nosso sentido, deixamos a ponte livre
            elif esperando[sentido] == 0:
                sentido_atual = None
                
            condicao.notify_all() # Acorda os carros para checarem as regras


# ==========================================
# EXECUÇÃO DOS TESTES
# ==========================================
if __name__ == "__main__":
    print("--- INICIANDO TESTE INSEGURO (GERANDO COLISÕES) ---")
    # Misturando carros dos dois sentidos chegando ao mesmo tempo
    threads_inseguras = []
    for i in range(4):
        threads_inseguras.append(threading.Thread(target=carro_inseguro, args=(i, "A")))
        threads_inseguras.append(threading.Thread(target=carro_inseguro, args=(i+4, "B")))
        
    for t in threads_inseguras: t.start()
    for t in threads_inseguras: t.join()

    time.sleep(0.5)

    print("\n--- INICIANDO TESTE SEGURO (CONTROLE ANTI-INANIÇÃO) ---")
    threads_seguras = []
    # Criamos um fluxo de 5 carros A e 5 carros B
    for i in range(5):
        threads_seguras.append(threading.Thread(target=carro_seguro, args=(i, "A")))
    for i in range(5):
        threads_seguras.append(threading.Thread(target=carro_seguro, args=(i+5, "B")))
        
    for t in threads_seguras: t.start()
    for t in threads_seguras: t.join()
    
    print("\n[FIM] Execução concluída.")