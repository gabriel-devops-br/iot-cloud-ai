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

Cada mensagem contém um identificador único, temperatura e umidade. O simulador permite gerar eventos válidos, inválidos e duplicados para testar o processamento da aplicação.

## 7. Mensageria e processamento de eventos

O RabbitMQ foi utilizado como intermediário entre o simulador e o consumidor Python.

O consumidor recebe as mensagens, valida os dados e realiza a persistência dos eventos válidos no PostgreSQL.

### 7.1 Eventos válidos

Os eventos que passam pelas validações são armazenados no banco de dados.

### 7.2 Eventos inválidos

Mensagens que apresentam dados fora dos limites definidos são encaminhadas para uma Dead Letter Queue (DLQ), separando informações inválidas do fluxo normal.

### 7.3 Idempotência

O identificador único do evento é utilizado para evitar registros duplicados. Quando uma mensagem já processada é recebida novamente, ela é identificada e ignorada.

Após o processamento, o consumidor confirma a mensagem por meio de ACK.

## 8. Banco de dados e persistência

O projeto utiliza PostgreSQL para armazenar os eventos processados.

Durante o desenvolvimento local, o banco pode ser executado por meio do Docker Compose. Na implantação pública, a API utiliza o PostgreSQL gerenciado pelo Neon.

A estrutura contempla o armazenamento dos eventos válidos e dos registros encaminhados para a DLQ.

A utilização de um banco relacional facilita consultas, integridade dos dados e consolidação de informações para a API.

## 9. Conteinerização e Docker Compose

O Docker foi utilizado para empacotar a aplicação e suas dependências, proporcionando maior consistência entre ambientes.

O Dockerfile utiliza a imagem Python 3.12 slim e configura a execução da aplicação com o usuário não privilegiado `appuser`.

O Docker Compose organiza os serviços do ambiente de desenvolvimento, incluindo API, RabbitMQ, PostgreSQL e consumidor.

Essa configuração facilita iniciar os serviços de forma integrada e reproduzir os testes.

## 10. Integração contínua

O projeto utiliza GitHub Actions para executar automaticamente os testes definidos com Pytest durante o fluxo de integração contínua.

O workflow está localizado em:

`.github/workflows/ci.yml`

As alterações são versionadas com Git e enviadas ao repositório GitHub.

A execução bem-sucedida do workflow confirma que a rotina automatizada de testes foi concluída sem erros.

## 11. Implantação em nuvem

A solução utiliza dois serviços gerenciados:

- Render: hospedagem pública da API Flask.
- Neon: hospedagem gerenciada do banco de dados PostgreSQL.

A API utiliza a variável de ambiente `DATABASE_URL` para estabelecer conexão com o banco. Essa configuração evita armazenar credenciais diretamente no código-fonte.

O RabbitMQ e o consumidor permanecem no ambiente de desenvolvimento local, executados com Docker Compose.

### 11.1 Endereços públicos

- API - Health: https://iot-cloud-ai.onrender.com/health
- API - Summary: https://iot-cloud-ai.onrender.com/summary

## 12. Decisões arquiteturais

### 12.1 Processamento em streaming

Foi adotado o processamento orientado a eventos com RabbitMQ. Essa abordagem permite receber mensagens e processá-las de forma assíncrona, sem depender de uma execução em lote.

### 12.2 Banco de dados

O PostgreSQL foi escolhido por ser adequado para armazenar eventos estruturados e executar consultas consolidadas.

O Neon foi utilizado como serviço gerenciado, reduzindo a necessidade de administrar diretamente a infraestrutura do banco.

### 12.3 Hospedagem da API

O Render foi escolhido para disponibilizar a API publicamente, permitindo testar os endpoints pela internet.

### 12.4 Organização e custos

O Docker Compose facilita a execução local dos componentes de desenvolvimento. A utilização de serviços gerenciados para API e banco reduz o esforço operacional.

Manter RabbitMQ e consumidor no ambiente local evita a necessidade de provisionar uma infraestrutura de mensageria permanentemente ativa para esta demonstração.

## 13. Testes e resultados

Foram realizados testes de disponibilidade da API pública, consulta de dados consolidados, processamento de mensagens, identificação de duplicidade e encaminhamento de eventos inválidos para a DLQ.

### 13.1 Disponibilidade pública

O endpoint `/health` retornou HTTP 200, confirmando a disponibilidade da API hospedada no Render.

### 13.2 Consulta consolidada

Durante a validação, o endpoint `/summary` retornou:

| Indicador | Resultado |
|---|---:|
| Total de eventos válidos | 3 |
| Temperatura média | 27,93 °C |
| Umidade média | 66,67% |

Os valores representam os registros existentes no banco no momento do teste.

### 13.3 Processamento de mensagens

Durante a execução do simulador, foram observados os seguintes resultados:

- Evento `sensor-7672-001`: processado.
- Evento `sensor-7672-001`: duplicado identificado e ignorado.
- Evento `sensor-7672-002`: inválido, encaminhado para DLQ.
- Evento `sensor-7672-003`: processado.

Também foi confirmada a existência do registro inválido na tabela `dead_letter_events` do banco Neon.

### 13.4 Integração contínua

O workflow do GitHub Actions foi executado com sucesso após as alterações realizadas no projeto.

## 14. Conclusão

O desenvolvimento do IoT Cloud AI permitiu aplicar conhecimentos de desenvolvimento de APIs, mensageria, bancos de dados, conteinerização, automação de testes e implantação em nuvem.

A solução demonstra como eventos produzidos por dispositivos IoT podem ser recebidos, validados e processados de forma assíncrona, com mecanismos para evitar duplicidade e separar mensagens inválidas.

A integração entre Render e Neon permitiu disponibilizar a API publicamente e manter os dados em um banco gerenciado na nuvem.

O projeto também proporcionou experiência prática com Git, GitHub Actions, Docker, Docker Compose, Python e serviços de computação em nuvem, consolidando conceitos importantes da área de DevOps.

## 15. Referências

- Python: https://www.python.org/
- Flask: https://flask.palletsprojects.com/
- RabbitMQ: https://www.rabbitmq.com/
- PostgreSQL: https://www.postgresql.org/
- Docker: https://docs.docker.com/
- GitHub Actions: https://docs.github.com/actions
- Render: https://render.com/docs
- Neon: https://neon.com/docs
