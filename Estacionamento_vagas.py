import threading
import time
import random

CAPACIDADE = 3
TOTAL_CARROS = 6

# ==========================================
# VERSÃO COM FALHA (Ultrapassa capacidade máxima)
# ==========================================
ocupacao_insegura = 0

def carro_inseguro(id_carro):
    global ocupacao_insegura
    
    # Checagem de limite sujeita à condição de corrida
    if ocupacao_insegura < CAPACIDADE:
        time.sleep(0.05) # O famoso atraso para forçar o erro
        
        ocupacao_insegura += 1
        print(f"[INSEGURO] Carro {id_carro} ENTROU. Ocupação atual: {ocupacao_insegura}/{CAPACIDADE}")
        
        time.sleep(0.1) # Fica um tempo estacionado
        
        ocupacao_insegura -= 1
        print(f"[INSEGURO] Carro {id_carro} SAIU. Ocupação atual: {ocupacao_insegura}/{CAPACIDADE}")
    else:
        print(f"[INSEGURO] Carro {id_carro} encontrou LOTADO e foi embora.")


# ==========================================
# VERSÃO CORRIGIDA (Controle com Semáforo)
# ==========================================
semaforo_vagas = threading.Semaphore(CAPACIDADE) # Inicializado com o número de vagas!
mutex_log = threading.Lock() # Apenas para organizar o contador visual do terminal
ocupacao_segura = 0

def carro_seguro(id_carro):
    global ocupacao_segura
    
    print(f"Carro {id_carro} aguardando na cancela...")
    
    # Tenta pegar uma vaga. Se o semáforo estiver zerado, ele bloqueia a thread automaticamente.
    semaforo_vagas.acquire() 
    
    with mutex_log: # Garante que o print e a soma da variável de tela não se misturem
        ocupacao_segura += 1
        print(f"[SEGURO] Carro {id_carro} ENTROU. Ocupação atual: {ocupacao_segura}/{CAPACIDADE}")
        
    time.sleep(random.uniform(0.1, 0.3)) # Tempo estacionado
    
    with mutex_log:
        ocupacao_segura -= 1
        print(f"[SEGURO] Carro {id_carro} SAIU. Ocupação atual: {ocupacao_segura}/{CAPACIDADE}")
        
    # Libera a vaga na cancela para o próximo
    semaforo_vagas.release() 


# ==========================================
# EXECUÇÃO DOS TESTES
# ==========================================
if __name__ == "__main__":
    print("--- INICIANDO TESTE INSEGURO (ESTOURO DE VAGAS) ---")
    threads_inseguras = [threading.Thread(target=carro_inseguro, args=(i,)) for i in range(TOTAL_CARROS)]
    for t in threads_inseguras: t.start()
    for t in threads_inseguras: t.join()

    time.sleep(0.5)

    print("\n--- INICIANDO TESTE SEGURO (CONTROLE DE CAPACIDADE) ---")
    threads_seguras = [threading.Thread(target=carro_seguro, args=(i,)) for i in range(TOTAL_CARROS)]
    for t in threads_seguras: t.start()
    for t in threads_seguras: t.join()
    
    print("\n[FIM] Execução concluída.")