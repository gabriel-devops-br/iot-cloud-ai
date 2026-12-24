# RELATÓRIO TÉCNICO — IoT Cloud AI

**Projeto:** IoT Cloud AI — Monitoramento de sensores com processamento de eventos  
**Autor:** Gabriel Marques Santos  
**Identificador acadêmico:** 7672  
**Área:** DevOps, Internet das Coisas e Computação em Nuvem  
**Repositório:** https://github.com/gabrielm-cloud/iot-cloud-ai

---

## 1. Introdução

O projeto IoT Cloud AI consiste no desenvolvimento de uma solução para simular o monitoramento de sensores IoT, receber eventos, validar informações, processar mensagens de forma assíncrona e armazenar os dados em um banco de dados relacional.

A solução foi desenvolvida utilizando Python, Flask, RabbitMQ, PostgreSQL e Docker. O objetivo é demonstrar, na prática, a integração entre desenvolvimento de APIs, mensageria, persistência de dados, conteinerização e integração contínua.

## 2. Objetivos

### 2.1 Objetivo geral

Desenvolver uma arquitetura de monitoramento IoT capaz de receber, processar e armazenar eventos de sensores, considerando confiabilidade, organização e possibilidade de evolução para ambientes em nuvem.

### 2.2 Objetivos específicos

- Desenvolver uma API REST com validação de dados.
- Simular sensores que produzem eventos.
- Implementar comunicação assíncrona utilizando RabbitMQ.
- Armazenar eventos no PostgreSQL.
- Implementar idempotência para evitar duplicidade.
- Encaminhar eventos inválidos para uma Dead Letter Queue (DLQ).
- Executar os serviços utilizando Docker Compose.
- Automatizar testes com Pytest e GitHub Actions.
- Documentar uma arquitetura futura de implantação em nuvem.

## 3. Arquitetura da solução

A arquitetura foi organizada em componentes independentes, responsáveis por etapas específicas do processamento.

O simulador representa os dispositivos IoT e publica mensagens. O RabbitMQ recebe essas mensagens e disponibiliza os eventos para o consumidor Python. O consumidor valida os dados e realiza a persistência no PostgreSQL.

A API REST permite consultar a disponibilidade do serviço e obter informações consolidadas dos eventos.

### 3.1 Fluxo de funcionamento

1. O simulador gera eventos de sensores.
2. As mensagens são publicadas no RabbitMQ.
3. O consumidor recebe os eventos.
4. Os dados são validados.
5. Eventos válidos são armazenados no PostgreSQL.
6. Eventos inválidos são encaminhados para a DLQ.
7. A API disponibiliza informações consolidadas.

## 4. Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python 3.12 | Linguagem de programação |
| Flask | Desenvolvimento da API REST |
| Gunicorn | Servidor WSGI |
| RabbitMQ 4 | Mensageria |
| PostgreSQL 16 | Banco de dados |
| Docker | Conteinerização |
| Docker Compose | Gerenciamento dos serviços |
| Pytest | Testes automatizados |
| Git e GitHub | Controle de versão |
| GitHub Actions | Integração contínua |
| Google Cloud | Arquitetura planejada para nuvem |

## 5. Desenvolvimento da API REST

A API foi desenvolvida utilizando Flask e disponibiliza três endpoints principais.

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | /health | Verificar disponibilidade |
| POST | /events | Receber e validar eventos |
| GET | /summary | Consultar dados consolidados |

A rota `/health` retorna o estado de funcionamento do serviço.

A rota `/events` valida os campos obrigatórios, os tipos de dados e os limites permitidos para temperatura e umidade. Também utiliza o identificador do evento para impedir registros duplicados.

A rota `/summary` consulta o PostgreSQL e retorna a quantidade de eventos e as médias de temperatura e umidade.

As respostas HTTP utilizadas incluem:

- HTTP 200: operação realizada com sucesso.
- HTTP 201: evento armazenado.
- HTTP 400: dados inválidos.
- HTTP 500: erro interno de processamento ou armazenamento.

## 6. Simulador IoT

Foi desenvolvido um simulador em Python para representar dispositivos responsáveis pela coleta de informações ambientais.

Os eventos
