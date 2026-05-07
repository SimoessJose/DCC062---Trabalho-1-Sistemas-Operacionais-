import threading
import time

BUFFER_SIZE = 5
buffer_inseguro = []
buffer_seguro = []

# ==========================================
# VERSÃO COM FALHA (Sem Sincronização)
# ==========================================
def produtor_inseguro(id_produtor):
    global buffer_inseguro
    for i in range(4):
        # Checa se tem espaço, mas pode perder a CPU antes de adicionar
        if len(buffer_inseguro) < BUFFER_SIZE:
            time.sleep(0.01) # Força a troca de contexto
            buffer_inseguro.append(f"Item_{id_produtor}_{i}")
            print(f"[INSEGURO] Produtor {id_produtor} adicionou. Tamanho do Buffer: {len(buffer_inseguro)}/{BUFFER_SIZE}")
        else:
            print(f"[INSEGURO] Produtor {id_produtor} encontrou buffer cheio.")

def consumidor_inseguro(id_consumidor):
    global buffer_inseguro
    for _ in range(4):
        # Checa se tem item, mas pode perder a CPU antes de remover
        if len(buffer_inseguro) > 0:
            time.sleep(0.02) # Força a troca de contexto
            try:
                item = buffer_inseguro.pop(0)
                print(f"[INSEGURO] Consumidor {id_consumidor} consumiu {item}. Tamanho: {len(buffer_inseguro)}")
            except IndexError:
                print(f"\n[ERRO CRÍTICO INSEGURO] Consumidor {id_consumidor} tentou remover de um buffer VAZIO!\n")
        else:
            print(f"[INSEGURO] Consumidor {id_consumidor} encontrou buffer vazio.")

# ==========================================
# VERSÃO CORRIGIDA (Com Semáforos e Mutex)
# ==========================================
mutex = threading.Lock()
espacos_vazios = threading.Semaphore(BUFFER_SIZE)
itens_disponiveis = threading.Semaphore(0)

def produtor_seguro(id_produtor):
    global buffer_seguro
    for i in range(4):
        espacos_vazios.acquire() # Só avança se houver espaço vazio
        
        with mutex: # Exclusão mútua na hora de mexer no array
            buffer_seguro.append(f"Item_{id_produtor}_{i}")
            print(f"[SEGURO] Produtor {id_produtor} adicionou. Tamanho: {len(buffer_seguro)}/{BUFFER_SIZE}")
            
        itens_disponiveis.release() # Sinaliza que há um novo item disponível

def consumidor_seguro(id_consumidor):
    global buffer_seguro
    for _ in range(4):
        itens_disponiveis.acquire() # Só avança se houver item disponível
        
        with mutex: # Exclusão mútua na hora de mexer no array
            item = buffer_seguro.pop(0)
            print(f"[SEGURO] Consumidor {id_consumidor} consumiu {item}. Tamanho: {len(buffer_seguro)}/{BUFFER_SIZE}")
            
        espacos_vazios.release() # Sinaliza que abriu um espaço no buffer

# ==========================================
# EXECUÇÃO DOS TESTES
# ==========================================
if __name__ == "__main__":
    print("--- INICIANDO TESTE INSEGURO ---")
    # Criando 3 produtores e 3 consumidores
    produtores_inseguros = [threading.Thread(target=produtor_inseguro, args=(i,)) for i in range(3)]
    consumidores_inseguros = [threading.Thread(target=consumidor_inseguro, args=(i,)) for i in range(3)]
    
    for t in produtores_inseguros + consumidores_inseguros: t.start()
    for t in produtores_inseguros + consumidores_inseguros: t.join()

    print("\n--- INICIANDO TESTE SEGURO ---")
    produtores_seguros = [threading.Thread(target=produtor_seguro, args=(i,)) for i in range(3)]
    consumidores_seguros = [threading.Thread(target=consumidor_seguro, args=(i,)) for i in range(3)]
    
    for t in produtores_seguros + consumidores_seguros: t.start()
    for t in produtores_seguros + consumidores_seguros: t.join()
    
    print("\n[FIM] Execução concluída.")