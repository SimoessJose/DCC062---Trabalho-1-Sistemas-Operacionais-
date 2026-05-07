import threading
import time

NUM_FILOSOFOS = 5

# Arrays de Locks (cada Lock é um garfo)
garfos_inseguros = [threading.Lock() for _ in range(NUM_FILOSOFOS)]
garfos_seguros = [threading.Lock() for _ in range(NUM_FILOSOFOS)]

# ==========================================
# VERSÃO COM FALHA (Gera Deadlock)
# ==========================================
def filosofo_inseguro(id_filosofo):
    garfo_esq = id_filosofo
    garfo_dir = (id_filosofo + 1) % NUM_FILOSOFOS
    
    print(f"[INSEGURO] Filósofo {id_filosofo} tentando pegar garfo ESQUERDO ({garfo_esq}).")
    garfos_inseguros[garfo_esq].acquire()
    print(f"[INSEGURO] Filósofo {id_filosofo} PEGOU garfo ESQUERDO ({garfo_esq}).")
    
    # O PULO DO GATO PARA O DEADLOCK: Forçamos todos a pegarem o esquerdo antes de tentarem o direito
    time.sleep(0.1) 
    
    print(f"[INSEGURO] Filósofo {id_filosofo} tentando pegar garfo DIREITO ({garfo_dir}).")
    
    # Tentamos pegar o segundo garfo com limite de tempo para não travar seu PC para sempre
    conseguiu_direito = garfos_inseguros[garfo_dir].acquire(timeout=2)
    
    if not conseguiu_direito:
        print(f"\n[ERRO CRÍTICO] DEADLOCK! Filósofo {id_filosofo} morreu de fome esperando o garfo {garfo_dir}.")
        garfos_inseguros[garfo_esq].release() # Devolve o que pegou para o script não travar
        return

    # Se chegasse aqui (não vai chegar), ele comeria
    print(f"[INSEGURO] Filósofo {id_filosofo} está COMENDO.")
    garfos_inseguros[garfo_dir].release()
    garfos_inseguros[garfo_esq].release()

# ==========================================
# VERSÃO CORRIGIDA (Quebra de Simetria)
# ==========================================
def filosofo_seguro(id_filosofo):
    garfo_esq = id_filosofo
    garfo_dir = (id_filosofo + 1) % NUM_FILOSOFOS
    
    # POLÍTICA DE CONTROLE: Pares pegam Esq->Dir, Ímpares pegam Dir->Esq
    if id_filosofo % 2 == 0:
        primeiro, segundo = garfo_esq, garfo_dir
        ordem = "ESQ->DIR"
    else:
        primeiro, segundo = garfo_dir, garfo_esq
        ordem = "DIR->ESQ"
        
    print(f"[SEGURO] Filósofo {id_filosofo} ({ordem}) tentará pegar o garfo {primeiro}.")
    garfos_seguros[primeiro].acquire()
    print(f"[SEGURO] Filósofo {id_filosofo} pegou garfo {primeiro}. Tentará o {segundo}.")
    
    time.sleep(0.05) # Mesmo com atraso, a quebra de simetria impede o deadlock!
    
    garfos_seguros[segundo].acquire()
    print(f"[SEGURO] Filósofo {id_filosofo} PEGOU OS DOIS GARFOS ({primeiro} e {segundo}) e está COMENDO.")
    time.sleep(0.1) # Tempo comendo
    print(f"[SEGURO] Filósofo {id_filosofo} terminou e soltou os garfos.")
    
    garfos_seguros[segundo].release()
    garfos_seguros[primeiro].release()

# ==========================================
# EXECUÇÃO DOS TESTES
# ==========================================
if __name__ == "__main__":
    print("--- INICIANDO TESTE INSEGURO (CRIANDO DEADLOCK) ---")
    threads_inseguras = [threading.Thread(target=filosofo_inseguro, args=(i,)) for i in range(NUM_FILOSOFOS)]
    for t in threads_inseguras: t.start()
    for t in threads_inseguras: t.join()

    time.sleep(1)

    print("\n--- INICIANDO TESTE SEGURO (PREVENÇÃO DE DEADLOCK) ---")
    threads_seguras = [threading.Thread(target=filosofo_seguro, args=(i,)) for i in range(NUM_FILOSOFOS)]
    for t in threads_seguras: t.start()
    for t in threads_seguras: t.join()
    
    print("\n[FIM] Execução concluída.")