import threading
import time

# Variáveis globais
contador_inseguro = 0
contador_seguro = 0
iteracoes = 10000

# Lock (Mutex) para a versão segura
mutex = threading.Lock()

# ==========================================
# VERSÃO COM FALHA (Forçando a Condição de Corrida)
# ==========================================
def incrementa_inseguro():
    global contador_inseguro
    for _ in range(iteracoes):
        valor_atual = contador_inseguro
        
        # Nesse meio tempo, a outra thread lê o MESMO 'contador_inseguro' desatualizado.
        time.sleep(0.00001) 
        
        valor_atual += 1
        contador_inseguro = valor_atual

def decrementa_inseguro():
    global contador_inseguro
    for _ in range(iteracoes):
        valor_atual = contador_inseguro
        
        time.sleep(0.00001) # Força a troca de contexto
        
        valor_atual -= 1
        contador_inseguro = valor_atual

# ==========================================
# VERSÃO CORRIGIDA (Com exclusão mútua)
# ==========================================
def incrementa_seguro():
    global contador_seguro
    for _ in range(iteracoes):
        with mutex:
            contador_seguro += 1

def decrementa_seguro():
    global contador_seguro
    for _ in range(iteracoes):
        with mutex:
            contador_seguro -= 1

# ==========================================
# EXECUÇÃO E COMPARAÇÃO
# ==========================================
if __name__ == "__main__":
    print("Iniciando teste do Contador Compartilhado...\n")

    # Testando a versão insegura
    t1 = threading.Thread(target=incrementa_inseguro)
    t2 = threading.Thread(target=decrementa_inseguro)
    
    t1.start()
    t2.start()
    
    t1.join()
    t2.join()
    
    print(f"[VERSÃO COM FALHA] Valor final esperado: 0")
    print(f"[VERSÃO COM FALHA] Valor final obtido: {contador_inseguro}")
    print("-> Note que o valor não é 0 devido à condição de corrida (race condition).\n")

    # Testando a versão segura
    t3 = threading.Thread(target=incrementa_seguro)
    t4 = threading.Thread(target=decrementa_seguro)
    
    t3.start()
    t4.start()
    
    t3.join()
    t4.join()
    
    print(f"[VERSÃO CORRIGIDA] Valor final esperado: 0")
    print(f"[VERSÃO CORRIGIDA] Valor final obtido: {contador_seguro}")
    print("-> O valor é exatamente 0 porque o Mutex garantiu a exclusão mútua na seção crítica.")