# -*- coding: utf-8 -*-

"""
 Exemplo de Comunicação Inter-Processos usando Memória Compartilhada em Python
 Autor: Felipe Isaia Faria
 Data: 04/10/2025
 Disciplina: Fundamentos de Sistemas Operacionais
 Professora: Ana Paula Canal
"""

import multiprocessing
import sys
import time
import os

# --- Constantes ---
DATA_SIZE = 10000

def writer_process(shared_counter, shared_finished, shared_message, lock):
    """
    Esta função representa o processo filho (ESCRITOR).
    Ela manipula os objetos de memória compartilhada.
    """
    print(f"Processo filho (PID: {os.getpid()}) iniciado - ESCRITOR")
    
    try:
        for i in range(DATA_SIZE):
            # Adquire o lock (equivalente a sem_wait) para entrar na seção crítica
            with lock:
                # Escreve os dados na memória compartilhada
                shared_counter.value = i
                message = f"Mensagem {i} do processo filho".encode('utf-8')
                # Limita a mensagem ao tamanho do buffer compartilhado
                shared_message.value = message[:len(shared_message.value)]

            # Mostrar progresso a cada 1000 mensagens
            if i % 1000 == 0:
                print(f"Filho: Escritas realizadas: {i}")
        
        # Sinaliza que terminou
        with lock:
            shared_finished.value = 1
            
    except Exception as e:
        print(f"Erro no processo escritor: {e}", file=sys.stderr)
    finally:
        print(f"Processo filho finalizou a escrita de {DATA_SIZE} mensagens")


def main():
    """Função principal que orquestra a comunicação via memória compartilhada."""
    
    print("=== Exemplo de Comunicação usando Memória Compartilhada (versão Python Multiplataforma) ===")
    print("Autor: Felipe Isaia Faria")
    print("Data: 04/10/2025\n")

    # --- Criação dos recursos compartilhados ---
    
    # Criar um Lock para sincronização (equivalente ao semáforo binário)
    lock = multiprocessing.Lock()
    
    # Criar objetos de memória compartilhada para cada variável da struct
    # 'i' para integer, 'c' para character array (bytes)
    shared_counter = multiprocessing.Value('i', -1)
    shared_finished = multiprocessing.Value('i', 0)
    shared_message = multiprocessing.Array('c', 256) # Buffer de 256 bytes

    # Criar o processo filho, passando os objetos compartilhados como argumentos
    process = multiprocessing.Process(
        target=writer_process, 
        args=(shared_counter, shared_finished, shared_message, lock)
    )
    
    # Marcar o tempo de início
    start_time = time.monotonic()
    
    # Iniciar o processo filho
    process.start()
    
    # --- Processo pai - LEITOR ---
    print(f"Processo pai (PID: {os.getpid()}) iniciado - LEITOR")
    
    last_counter = -1
    messages_read = 0
    
    while True:
        # Adquire o lock para ler de forma segura
        with lock:
            # Verificar se há novos dados
            if shared_counter.value > last_counter:
                last_counter = shared_counter.value
                messages_read += 1
                
                # Acessa a mensagem lida (opcional)
                # current_message = shared_message.value.decode('utf-8', errors='ignore')

                # Mostrar progresso a cada 1000 mensagens
                if messages_read % 1000 == 0:
                    print(f"Pai: Leituras realizadas: {messages_read}")

            # Verificar se o filho terminou
            if shared_finished.value == 1:
                break # Sai do loop principal

        # Pequena pausa para evitar "busy waiting" (consumo excessivo de CPU)
        # Em um sistema real, um mecanismo de sinalização mais eficiente (como Condition ou Event) seria melhor.
        time.sleep(0.00001)

    # Aguardar o processo filho terminar completamente
    process.join()
    
    # Marcar o tempo de fim
    end_time = time.monotonic()
    
    # Calcular tempo decorrido
    elapsed_time = end_time - start_time
    
    print("\n=== Resultados ===")
    print(f"Total de mensagens lidas: {messages_read}")
    print(f"Tempo total de execução: {elapsed_time:.6f} segundos")
    if elapsed_time > 0:
        transfer_rate = messages_read / elapsed_time
        print(f"Taxa de transferência: {transfer_rate:.2f} mensagens/segundo")
        
    print("\n=== Características da Memória Compartilhada (com multiprocessing) ===")
    print("- Comunicação bidirecional")
    print("- Acesso direto à memória (alta velocidade)")
    print("- Requer sincronização explícita (Locks, Semaphores)")
    print("- Ideal para compartilhamento de grandes volumes de dados de forma multiplataforma")


if __name__ == "__main__":
    # O 'if __name__ == "__main__"' é ESSENCIAL para o multiprocessing no Windows
    multiprocessing.freeze_support()
    main()
