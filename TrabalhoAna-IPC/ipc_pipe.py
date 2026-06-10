"""
 Exemplo de Comunicação Inter-Processos usando Pipes em Python 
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

def writer_process(pipe_conn):
    """
    Esta função representa o processo filho (ESCRITOR).
    Ela recebe uma ponta do pipe para escrever os dados.
    """
    print(f"Processo filho (PID: {os.getpid()}) iniciado - ESCRITOR")
    
    try:
        # Enviar dados através do pipe
        for i in range(DATA_SIZE):
            message = f"Mensagem {i} do processo filho"
            pipe_conn.send(message)
            
            # Mostrar progresso a cada 1000 mensagens
            if i % 1000 == 0:
                print(f"Filho: Enviadas {i} mensagens")
        
    except Exception as e:
        print(f"Erro no processo escritor: {e}", file=sys.stderr)
    finally:
        # Fechar a conexão do pipe é crucial para sinalizar o fim da comunicação
        pipe_conn.close()
        print(f"Processo filho finalizou o envio de {DATA_SIZE} mensagens")


def main():
    """Função principal que orquestra a comunicação via pipe."""
    
    print("=== Exemplo de Comunicação usando Pipes em Python ===")
    print("Autor: Felipe Isaia Faria")
    print("Data: 04/10/2025\n")
    
    # Criar o pipe. Retorna duas pontas de conexão.
    parent_conn, child_conn = multiprocessing.Pipe()
    
    # Criar o processo filho
    # - target: a função que o processo executará
    # - args: os argumentos para a função target
    process = multiprocessing.Process(target=writer_process, args=(child_conn,))
    
    # Marcar o tempo de início
    start_time = time.monotonic()
    
    # Iniciar o processo filho
    process.start()
    
    # O processo pai não vai escrever, então podemos fechar a ponta de escrita dele (boa prática)
    child_conn.close()
    
    # --- Processo pai - LEITOR ---
    print(f"Processo pai (PID: {os.getpid()}) iniciado - LEITOR")
    
    messages_received = 0
    
    # Ler dados do pipe
    try:
        # O loop continua enquanto houver dados para receber.
        # recv() irá bloquear até receber algo.
        # Lançará EOFError quando o outro lado fechar a conexão.
        while True:
            parent_conn.recv() # Recebe e descarta a mensagem, apenas para contagem
            messages_received += 1
            
            # Mostrar progresso a cada 1000 mensagens
            if messages_received % 1000 == 0:
                print(f"Pai: Recebidas {messages_received} mensagens")
    except EOFError:
        print("Pai: Pipe fechado pelo filho. Finalizando a leitura.")
    except Exception as e:
        print(f"Erro no processo leitor: {e}", file=sys.stderr)

    # Aguardar o processo filho terminar
    process.join()
    
    # Marcar o tempo de fim
    end_time = time.monotonic()
    
    # Calcular tempo decorrido
    elapsed_time = end_time - start_time
    
    print("\n=== Resultados ===")
    print(f"Total de mensagens recebidas: {messages_received}")
    print(f"Tempo total de execução: {elapsed_time:.6f} segundos")
    if elapsed_time > 0:
        transfer_rate = messages_received / elapsed_time
        print(f"Taxa de transferência: {transfer_rate:.2f} mensagens/segundo")
    
    print("\n=== Características dos Pipes (com multiprocessing) ===")
    print("- Comunicação bidirecional (por padrão, mas usada como unidirecional aqui)")
    print("- Sincronização e bufferização gerenciadas pela biblioteca")
    print("- Ideal para comunicação entre processos de forma segura e multiplataforma")


if __name__ == "__main__":
    # O 'if __name__ == "__main__"' é ESSENCIAL para o multiprocessing no Windows
    multiprocessing.freeze_support() # Necessário para criar executáveis congelados
    main()

