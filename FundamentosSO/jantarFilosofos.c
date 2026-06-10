#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <pthread.h>
#include <semaphore.h>

#define NUM_FILOSOFOS 5

// Semáforos para os garfos (recursos compartilhados)
sem_t garfos[NUM_FILOSOFOS];

// Semáforo para controlar o acesso à sala (evita Deadlock)
// Permite no máximo (NUM_FILOSOFOS - 1) filósofos tentando comer
sem_t sala_de_jantar;

// Função auxiliar para identificar o garfo à esquerda e à direita
int garfo_esquerda(int id) {
    return id;
}

int garfo_direita(int id) {
    return (id + 1) % NUM_FILOSOFOS;
}

// Comportamento do Filósofo
void* filosofo(void* num) {
    int id = *(int*)num;
    
    while (1) {
        // 1. PENSANDO
        printf("Filósofo %d está PENSANDO.\n", id);
        sleep(rand() % 3 + 1); // Pensa por um tempo aleatório (1 a 3s)

        // 2. TENTANDO ENTRAR NA SALA (Mecanismo Anti-Deadlock)
        sem_wait(&sala_de_jantar);
        
        // 3. PEGANDO GARFOS (Entrando na Seção Crítica)
        printf("Filósofo %d está com FOME e vai tentar pegar os garfos.\n", id);

        // Pega garfo da esquerda
        sem_wait(&garfos[garfo_esquerda(id)]);
        printf("Filósofo %d pegou o garfo da esquerda (%d).\n", id, garfo_esquerda(id));

        // Pega garfo da direita
        sem_wait(&garfos[garfo_direita(id)]);
        printf("Filósofo %d pegou o garfo da direita (%d).\n", id, garfo_direita(id));

        // 4. COMENDO (Seção Crítica)
        printf("--> Filósofo %d está COMENDO (Macarronada).\n", id);
        sleep(rand() % 3 + 1); // Come por um tempo aleatório

        // 5. LIBERANDO GARFOS (Saindo da Seção Crítica)
        sem_post(&garfos[garfo_esquerda(id)]);
        sem_post(&garfos[garfo_direita(id)]);
        printf("Filósofo %d soltou os garfos.\n", id);

        // 6. SAINDO DA SALA
        sem_post(&sala_de_jantar);
    }
}

int main() {
    pthread_t threads[NUM_FILOSOFOS];
    int ids[NUM_FILOSOFOS];
    
    // Inicialização dos semáforos
    // O segundo parâmetro 0 indica que o semáforo é compartilhado entre threads do mesmo processo
    for (int i = 0; i < NUM_FILOSOFOS; i++) {
        sem_init(&garfos[i], 0, 1); // Cada garfo é um Mutex (valor 1)
    }
    
    // Inicializa a sala com N-1 permissões (solução para evitar Deadlock)
    sem_init(&sala_de_jantar, 0, NUM_FILOSOFOS - 1);

    printf("--- Jantar dos Filósofos Iniciado ---\n");

    // Criação das threads
    for (int i = 0; i < NUM_FILOSOFOS; i++) {
        ids[i] = i;
        if (pthread_create(&threads[i], NULL, filosofo, &ids[i]) != 0) {
            perror("Falha ao criar thread");
            return 1;
        }
    }

    // Aguarda as threads (na prática, como é um loop infinito, o programa roda até ser interrompido)
    for (int i = 0; i < NUM_FILOSOFOS; i++) {
        pthread_join(threads[i], NULL);
    }

    // Destruição dos semáforos (código inalcançável no loop infinito, mas boa prática)
    for (int i = 0; i < NUM_FILOSOFOS; i++) {
        sem_destroy(&garfos[i]);
    }
    sem_destroy(&sala_de_jantar);

    return 0;
}