# IoT Cloud AI

**Solução de monitoramento IoT com processamento de eventos, mensageria, persistência em nuvem e API REST.**

## Sobre o projeto

O IoT Cloud AI é um projeto desenvolvido como parte dos estudos em DevOps, com o objetivo de demonstrar a construção de uma arquitetura de Internet das Coisas (IoT), integrando API REST, mensageria, processamento assíncrono e banco de dados gerenciado.

A solução utiliza um simulador de sensores para gerar eventos, que são encaminhados ao RabbitMQ e processados por um consumidor Python.

Os eventos válidos são armazenados no PostgreSQL do Neon. Eventos duplicados são ignorados, enquanto mensagens inválidas são encaminhadas para uma Dead Letter Queue (DLQ).

A API REST está publicada no Render e disponibiliza os dados processados.

## Arquitetura

```text
       SIMULADOR IoT
             |
             v
          RabbitMQ
             |
             v
      CONSUMIDOR PYTHON
             |
       +-----+------+
       |            |
       v            v
 Eventos válidos  Eventos inválidos
       |            |
       v            v
   NEON PostgreSQL  DLQ
       |
       +----------------+
       |                |
       v                v
    API REST         Dashboard
    (Render)         Web
       |
       v
  Consulta dos dados
```

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.12 | Desenvolvimento |
| Flask | API REST |
| Gunicorn | Servidor da aplicação |
| RabbitMQ 4 | Mensageria |
| PostgreSQL 16 | Banco de dados |
| Neon | PostgreSQL gerenciado em nuvem |
| Docker | Containerização |
| Docker Compose | Orquestração dos serviços |
| Pytest | Testes automatizados |
| GitHub Actions | Integração contínua |
| Render | Hospedagem da API |
| Chart.js | Visualização de dados |

## Funcionalidades

- Simulação de eventos de sensores IoT.
- Comunicação assíncrona com RabbitMQ.
- Processamento e validação de mensagens.
- Identificação e tratamento de eventos duplicados.
- Confirmação de mensagens após processamento.
- Encaminhamento de eventos inválidos para DLQ.
- Persistência dos dados no Neon PostgreSQL.
- API REST para consulta dos resultados.
- Dashboard web para visualização dos dados.
- Execução dos serviços em containers Docker.
- Pipeline de integração contínua com GitHub Actions.

## Endpoints da API

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/health` | Verifica a disponibilidade da API |
| POST | `/events` | Recebe e valida eventos |
| GET | `/summary` | Retorna o resumo dos eventos |

### Exemplo de resposta — `/health`

```json
{
  "matricula": "7672",
  "service": "IoT Cloud AI",
  "status": "online"
}
```

### Exemplo de resposta — `/summary`

```json
{
  "average_humidity": 66.6667,
  "average_temperature": 27.9333,
  "total_events": 3
}
```

*Valores correspondentes a uma execução de demonstração.*

## Implantação em nuvem

O projeto utiliza serviços de nuvem para disponibilização da API e armazenamento dos dados.

- **Render:** hospedagem pública da API Flask.
- **Neon:** banco de dados PostgreSQL gerenciado.
- **GitHub Actions:** execução automatizada do pipeline de integração contínua.

A mensageria RabbitMQ e o consumidor Python são executados por meio do Docker Compose no ambiente de desenvolvimento.

### API pública

- Health: https://iot-cloud-ai.onrender.com/health
- Resumo: https://iot-cloud-ai.onrender.com/summary

## Como executar o projeto

### 1. Clonar o repositório

```bash
git clone https://github.com/gabrielm-cloud/iot-cloud-ai.git
cd iot-cloud-ai
```

### 2. Criar o ambiente virtual

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar as variáveis de ambiente

Crie o arquivo `.env` utilizando `.env.example` como referência.

Configure as credenciais do RabbitMQ, PostgreSQL e a variável `DATABASE_URL` para conexão com o Neon.

**Importante:** não compartilhe credenciais e não envie o arquivo `.env` para o GitHub.

### 5. Iniciar os serviços

```bash
docker compose up -d --build
```

### 6. Executar o simulador

```bash
python iot/simulator.py
```

### 7. Testar a API local

```bash
curl http://localhost:8080/health
```

```bash
curl http://localhost:8080/summary
```

## Testes e qualidade

O projeto utiliza Pytest e GitHub Actions para automatizar a validação das alterações.

Foram realizados testes de:

- Disponibilidade da API.
- Validação de dados e respostas HTTP 200 e 400.
- Processamento de eventos.
- Idempotência de mensagens.
- Encaminhamento de mensagens inválidas para DLQ.
- Persistência no PostgreSQL.
- Execução do container com usuário não-root.
- Integração contínua com GitHub Actions.

## Repositório

GitHub: https://github.com/gabrielm-cloud/iot-cloud-ai

## Autor

**Gabriel Marques Santos**

Projeto desenvolvido como parte dos estudos em DevOps, computação em nuvem, automação e Internet das Coisas.

---

*Projeto desenvolvido para fins educacionais e de aprendizado prático em arquitetura de sistemas, infraestrutura e tecnologias de nuvem.*
