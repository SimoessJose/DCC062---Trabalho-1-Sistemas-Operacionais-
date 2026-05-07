import threading
import time

# Recursos compartilhados
banco_inseguro = "Dado_Inicial"
banco_seguro = "Dado_Inicial"

# ==========================================
# VERSÃO COM FALHA (Inconsistência de leitura/escrita)
# ==========================================
def leitor_inseguro(id_leitor):
    global banco_inseguro
    print(f"[INSEGURO] Leitor {id_leitor} começou a ler...")
    # Lê o dado atual, mas pode ser interrompido no meio da leitura
    time.sleep(0.01) 
    print(f"[INSEGURO] Leitor {id_leitor} terminou e leu: '{banco_inseguro}'")

def escritor_inseguro(id_escritor):
    global banco_inseguro
    print(f"[INSEGURO] Escritor {id_escritor} começou a escrever...")
    # O escritor atualiza o dado em duas partes para simular uma operação demorada
    banco_inseguro = f"Dado_Escritor_{id_escritor}_Parte1"
    time.sleep(0.02) # FORÇA A TROCA: Leitores vão ler o dado quebrado aqui!
    banco_inseguro += "_Parte2"
    print(f"[INSEGURO] Escritor {id_escritor} finalizou a escrita: '{banco_inseguro}'")

# ==========================================
# VERSÃO CORRIGIDA (Controle de Acesso)
# ==========================================
leitores_ativos = 0
mutex_leitores = threading.Lock() # Protege o contador de leitores
mutex_escrita = threading.Lock()  # Protege o banco de dados (exclusividade do escritor)

def leitor_seguro(id_leitor):
    global leitores_ativos, banco_seguro
    
    # 1. Entrada do Leitor
    with mutex_leitores:
        leitores_ativos += 1
        if leitores_ativos == 1:
            mutex_escrita.acquire() # O primeiro leitor bloqueia qualquer escritor
            
    # 2. Seção Crítica de Leitura (Múltiplos leitores podem estar aqui ao mesmo tempo!)
    print(f"[SEGURO] Leitor {id_leitor} entrou e está lendo...")
    time.sleep(0.02) # Simula tempo de leitura
    dado_lido = banco_seguro
    print(f"[SEGURO] Leitor {id_leitor} terminou e leu: '{dado_lido}'")
    
    # 3. Saída do Leitor
    with mutex_leitores:
        leitores_ativos -= 1
        if leitores_ativos == 0:
            mutex_escrita.release() # O último leitor libera o acesso para os escritores

def escritor_seguro(id_escritor):
    global banco_seguro
    
    # Bloqueia tudo (leitores e outros escritores)
    mutex_escrita.acquire()
    
    print(f"[SEGURO] Escritor {id_escritor} conseguiu ACESSO EXCLUSIVO e começou a escrever...")
    # Atualiza o dado em duas partes (agora seguro, ninguém vai ler no meio)
    banco_seguro = f"Dado_Escritor_{id_escritor}_Parte1"
    time.sleep(0.03) 
    banco_seguro += "_Parte2"
    print(f"[SEGURO] Escritor {id_escritor} finalizou a escrita: '{banco_seguro}'")
    
    # Libera o acesso
    mutex_escrita.release()

# ==========================================
# EXECUÇÃO DOS TESTES
# ==========================================
if __name__ == "__main__":
    print("--- INICIANDO TESTE INSEGURO ---")
    # Lança 1 escritor e 3 leitores misturados
    t_escritor = threading.Thread(target=escritor_inseguro, args=(1,))
    t_leitores = [threading.Thread(target=leitor_inseguro, args=(i,)) for i in range(1, 4)]
    
    t_escritor.start()
    for t in t_leitores: t.start()
    
    t_escritor.join()
    for t in t_leitores: t.join()

    time.sleep(0.5)

    print("\n--- INICIANDO TESTE SEGURO ---")
    t_escritor_seguro = threading.Thread(target=escritor_seguro, args=(1,))
    t_leitores_seguros = [threading.Thread(target=leitor_seguro, args=(i,)) for i in range(1, 4)]
    
    # Iniciamos os leitores primeiro e o escritor logo em seguida
    for t in t_leitores_seguros: t.start()
    t_escritor_seguro.start()
    
    t_escritor_seguro.join()
    for t in t_leitores_seguros: t.join()
    
    print("\n[FIM] Execução concluída.")