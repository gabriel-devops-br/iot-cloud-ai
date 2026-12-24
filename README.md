# IoT Cloud AI

**Solução tecnológica de monitoramento IoT com processamento de eventos, mensageria e armazenamento de dados.**

## Sobre o projeto

O IoT Cloud AI é um projeto desenvolvido para demonstrar a construção de uma solução de Internet das Coisas (IoT), integrando uma API REST, processamento assíncrono de mensagens, banco de dados e infraestrutura baseada em containers.

A aplicação utiliza um simulador de sensores para gerar eventos, que são enviados ao RabbitMQ e processados por um consumidor Python. Os dados válidos são armazenados no PostgreSQL, enquanto eventos inválidos são encaminhados para uma Dead Letter Queue (DLQ).

O projeto também contempla uma arquitetura planejada para evolução e implantação em serviços de computação em nuvem.

## Arquitetura

```text
       SIMULADOR IoT
             |
             v
          RabbitMQ
             |
             v
       CONSUMIDOR PYTHON
          /       \
         /         \
   Eventos       Eventos
   válidos       inválidos
      |              |
      v              v
  PostgreSQL       DLQ
      |
      v
   API REST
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
| Docker | Containerização |
| Docker Compose | Orquestração local |
| Pytest | Testes automatizados |
| GitHub Actions | Integração contínua |
| Google Cloud | Arquitetura planejada para nuvem |

## Funcionalidades

- Simulação de eventos de sensores IoT.
- Comunicação assíncrona com RabbitMQ.
- Processamento e validação de mensagens.
- Identificação de eventos duplicados.
- Confirmação de mensagens após processamento.
- Encaminhamento de eventos inválidos para DLQ.
- Persistência de dados no PostgreSQL.
- API REST para consulta dos resultados.
- Execução da aplicação em containers Docker.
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
  "average_humidity": 63.75,
  "average_temperature": 28.1,
  "total_events": 8
}
```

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

Configure as credenciais locais do RabbitMQ e PostgreSQL, sem compartilhar senhas no repositório.

### 5. Iniciar os serviços

```bash
docker compose up -d --build
```

### 6. Executar o consumidor

```bash
python iot/consumer.py
```

### 7. Executar o simulador

Em outro terminal:

```bash
python iot/simulator.py
```

### 8. Testar a API

```bash
curl http://localhost:8080/health
```

```bash
curl http://localhost:8080/summary
```

## Testes e qualidade

O projeto conta com testes automatizados utilizando Pytest e integração contínua pelo GitHub Actions.

Foram realizados testes de:

- Disponibilidade da API.
- Validação de dados.
- Respostas HTTP 200 e 400.
- Processamento de eventos.
- Idempotência.
- Encaminhamento de mensagens inválidas para DLQ.
- Persistência no PostgreSQL.
- Execução do container com usuário não-root.

## Arquitetura em nuvem

A evolução planejada considera serviços do Google Cloud, como:

- Cloud Run para execução de aplicações.
- Pub/Sub para mensageria gerenciada.
- Cloud SQL para banco de dados PostgreSQL.

**Status:** arquitetura proposta e não implantada. O desenvolvimento e os testes atuais foram realizados no ambiente local, sem contratação de infraestrutura em nuvem.

## Estrutura do projeto

```text
iot-cloud-ai/
├── app/
├── iot/
├── ai/
├── tests/
├── data/
├── reports/
├── .github/
│   └── workflows/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── run.py
├── pytest.ini
├── .env.example
└── README.md
```

## Autor

**Gabriel Marques Santos**

Projeto desenvolvido como parte dos estudos em DevOps, computação em nuvem, automação e Internet das Coisas.

- GitHub: [gabrielm-cloud](https://github.com/gabrielm-cloud)
- Repositório: [IoT Cloud AI](https://github.com/gabrielm-cloud/iot-cloud-ai)

---

*Projeto desenvolvido para fins educacionais e de aprendizado prático em arquitetura de sistemas, infraestrutura e tecnologias de nuvem.*
