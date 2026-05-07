import threading
import time

CADEIRAS = 3
TOTAL_CLIENTES = 6

# ==========================================
# VERSÃO COM FALHA (Estouro de Cadeiras e dessincronização)
# ==========================================
clientes_esperando_inseguro = 0

def barbeiro_inseguro():
    global clientes_esperando_inseguro
    for _ in range(TOTAL_CLIENTES):
        if clientes_esperando_inseguro > 0:
            # Tempo para simular a condição de corrida no decremento
            time.sleep(0.01) 
            clientes_esperando_inseguro -= 1
            print(f"[INSEGURO] Barbeiro cortando cabelo. Cadeiras ocupadas: {clientes_esperando_inseguro}/{CADEIRAS}")
        else:
            print("[INSEGURO] Barbeiro dormindo... zzz")
            time.sleep(0.05)

def cliente_inseguro(id_cliente):
    global clientes_esperando_inseguro
    print(f"[INSEGURO] Cliente {id_cliente} chegou na barbearia.")
    
    # Todos checam ao mesmo tempo se tem vaga e acabam sobrepondo a contagem
    if clientes_esperando_inseguro < CADEIRAS:
        time.sleep(0.02) # Força a troca de contexto
        clientes_esperando_inseguro += 1
        print(f"[INSEGURO] Cliente {id_cliente} SENTOU. Cadeiras ocupadas: {clientes_esperando_inseguro}/{CADEIRAS}")
    else:
        print(f"[INSEGURO] Cliente {id_cliente} foi embora, barbearia cheia.")


# ==========================================
# VERSÃO CORRIGIDA (Controle com Mutex e Semáforos)
# ==========================================
clientes_esperando_seguro = 0
mutex_cadeiras = threading.Lock()      # Protege a contagem das cadeiras
sem_clientes = threading.Semaphore(0)  # Barbeiro dorme se for 0
sem_barbeiro = threading.Semaphore(0)  # Cliente espera o barbeiro ficar pronto
barbearia_aberta = True                # Flag para o barbeiro saber quando ir para casa

def barbeiro_seguro():
    global clientes_esperando_seguro # <--- MOVEMOS PARA O TOPO DA FUNÇÃO!
    
    while barbearia_aberta or clientes_esperando_seguro > 0:
        # Barbeiro tenta pegar um cliente. Se não tiver, ele "dorme" até ser acordado.
        sucesso = sem_clientes.acquire(timeout=0.5) 
        if not sucesso:
            if barbearia_aberta:
                print("[SEGURO] Barbeiro dormindo na cadeira... zzz")
            continue
            
        # Tira um cliente da sala de espera
        with mutex_cadeiras:
            clientes_esperando_seguro -= 1 # Agora o global já foi declarado lá em cima
            
        sem_barbeiro.release() # Avisa o cliente específico que a cadeira de corte está pronta
        print("[SEGURO] Barbeiro CORTANDO o cabelo de um cliente.")
        time.sleep(0.1) # Simula o tempo do corte de cabelo
        print("[SEGURO] Barbeiro TERMINOU o corte.")

def cliente_seguro(id_cliente):
    global clientes_esperando_seguro
    
    time.sleep(id_cliente * 0.05) # Clientes chegam em tempos ligeiramente diferentes
    
    with mutex_cadeiras: # Checagem segura das cadeiras
        if clientes_esperando_seguro < CADEIRAS:
            clientes_esperando_seguro += 1
            print(f"[SEGURO] Cliente {id_cliente} chegou e SENTOU. Esperando: {clientes_esperando_seguro}/{CADEIRAS}")
            tem_vaga = True
            sem_clientes.release() # Acorda o barbeiro (sinaliza que tem cliente)
        else:
            print(f"[SEGURO] Cliente {id_cliente} chegou e FOI EMBORA (barbearia lotada).")
            tem_vaga = False
            
    if tem_vaga:
        sem_barbeiro.acquire() # Cliente aguarda sua vez de sentar na cadeira de corte
        print(f"[SEGURO] Cliente {id_cliente} sentou na cadeira principal e está tendo o cabelo cortado.")


# ==========================================
# EXECUÇÃO DOS TESTES
# ==========================================
if __name__ == "__main__":
    print("--- INICIANDO TESTE INSEGURO ---")
    t_barbeiro_ins = threading.Thread(target=barbeiro_inseguro)
    t_clientes_ins = [threading.Thread(target=cliente_inseguro, args=(i,)) for i in range(TOTAL_CLIENTES)]
    
    t_barbeiro_ins.start()
    for t in t_clientes_ins: t.start()
    
    t_barbeiro_ins.join()
    for t in t_clientes_ins: t.join()

    time.sleep(0.5)

    print("\n--- INICIANDO TESTE SEGURO ---")
    barbearia_aberta = True
    t_barbeiro_seg = threading.Thread(target=barbeiro_seguro)
    t_clientes_seg = [threading.Thread(target=cliente_seguro, args=(i,)) for i in range(TOTAL_CLIENTES)]
    
    t_barbeiro_seg.start()
    time.sleep(0.1) # Garante que o barbeiro chegue primeiro e durma
    for t in t_clientes_seg: t.start()
    
    for t in t_clientes_seg: t.join()
    
    # Fecha a barbearia e espera o barbeiro terminar e ir embora
    barbearia_aberta = False
    t_barbeiro_seg.join()
    
    print("\n[FIM] Execução concluída.")