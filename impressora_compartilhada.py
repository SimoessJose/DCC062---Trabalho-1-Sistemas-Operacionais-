import threading
import time
import queue

TOTAL_PROCESSOS = 3

def gerar_documento(id_processo):
    return [
        f"Página 1 do Processo {id_processo}",
        f"Página 2 do Processo {id_processo}",
        f"Página 3 do Processo {id_processo}"
    ]

# ==========================================
# VERSÃO COM FALHA (Embaralhamento de Saída)
# ==========================================
def processo_inseguro(id_processo):
    documento = gerar_documento(id_processo)
    print(f"[INSEGURO] Processo {id_processo} mandou imprimir direto no hardware.")
    
    # Cada processo tenta imprimir linha a linha ao mesmo tempo
    for linha in documento:
        print(f"[IMPRESSORA INSEGURA] {linha}")
        time.sleep(0.05) # Força a troca de contexto entre as linhas


# ==========================================
# VERSÃO CORRIGIDA (Fila de Impressão e Spooler)
# ==========================================
fila_impressao = queue.Queue()       # Garante a ordem de chegada (FIFO)
impressora_lock = threading.Lock()   # Garante exclusividade do dispositivo físico
spooler_ativo = True                 # Controla a vida da thread da impressora

def spooler_impressora():
    # Essa thread simula o serviço de impressão em background do Sistema Operacional
    while spooler_ativo or not fila_impressao.empty():
        try:
            # Tenta pegar um documento da fila (aguarda até 0.5s)
            id_proc, documento = fila_impressao.get(timeout=0.5)
            
            with impressora_lock: # Adquire acesso exclusivo ao hardware da impressora
                print(f"\n[SEGURO] --- INICIANDO impressão do Proc {id_proc} ---")
                for linha in documento:
                    print(f"[IMPRESSORA SEGURA] {linha}")
                    time.sleep(0.05) # Tempo físico de impressão
                print(f"[SEGURO] --- FIM da impressão do Proc {id_proc} ---")
                
            fila_impressao.task_done()
        except queue.Empty:
            continue

def processo_seguro(id_processo):
    documento = gerar_documento(id_processo)
    # Ao invés de imprimir, o processo apenas coloca na fila e vai cuidar da sua vida
    fila_impressao.put((id_processo, documento))
    print(f"[SEGURO] Processo {id_processo} enviou documento para a FILA de impressão.")


# ==========================================
# EXECUÇÃO DOS TESTES
# ==========================================
if __name__ == "__main__":
    print("--- INICIANDO TESTE INSEGURO (EMBARALHAMENTO) ---")
    threads_inseguras = [threading.Thread(target=processo_inseguro, args=(i,)) for i in range(TOTAL_PROCESSOS)]
    for t in threads_inseguras: t.start()
    for t in threads_inseguras: t.join()

    time.sleep(0.5)

    print("\n--- INICIANDO TESTE SEGURO (SPOOLER DE IMPRESSÃO) ---")
    spooler_ativo = True
    # Iniciamos o serviço da impressora em background
    t_spooler = threading.Thread(target=spooler_impressora)
    t_spooler.start()
    
    # Processos mandam documentos para a fila em ordem quase simultânea
    threads_seguras = [threading.Thread(target=processo_seguro, args=(i,)) for i in range(TOTAL_PROCESSOS)]
    for t in threads_seguras: t.start()
    for t in threads_seguras: 
        t.join()
        time.sleep(0.02) # Leve atraso só para garantir que o id 0 chegue na fila antes do 1
        
    # Espera a fila esvaziar e desliga a impressora
    fila_impressao.join()
    spooler_ativo = False
    t_spooler.join()
    
    print("\n[FIM] Execução concluída. Todos os problemas finalizados!")