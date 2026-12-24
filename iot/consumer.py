
import json
import os

import pika
import psycopg2
from psycopg2.extras import Json


# Configurações do RabbitMQ
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_USER = os.getenv("RABBITMQ_USER")
RABBITMQ_PASSWORD = os.getenv("RABBITMQ_PASSWORD")

# Configurações do banco de dados
DATABASE_URL = os.getenv("DATABASE_URL")

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_DB = os.getenv("POSTGRES_DB")
POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")

# Filas
QUEUE = "iot_events"
DLQ = "iot_events_dlq"


def connect_database():
    """Conecta ao Neon ou ao PostgreSQL local."""

    if DATABASE_URL:
        return psycopg2.connect(
            DATABASE_URL,
            sslmode="require"
        )

    return psycopg2.connect(
        host=POSTGRES_HOST,
        database=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD
    )


def process_event(channel, method, properties, body):
    try:
        event = json.loads(body)

        if not isinstance(event, dict):
            raise ValueError("O evento precisa ser um objeto JSON")

        event_id = event.get("event_id")
        temperature = event.get("temperature")
        humidity = event.get("humidity")

        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("event_id inválido")

        if len(event_id) > 100:
            raise ValueError("event_id excede 100 caracteres")

        if (
            isinstance(temperature, bool)
            or not isinstance(temperature, (int, float))
        ):
            raise ValueError("Temperatura inválida")

        if not -50 <= temperature <= 100:
            raise ValueError("Temperatura fora do intervalo")

        if (
            isinstance(humidity, bool)
            or not isinstance(humidity, (int, float))
        ):
            raise ValueError("Umidade inválida")

        if not 0 <= humidity <= 100:
            raise ValueError("Umidade fora do intervalo")

        # Salva o evento no banco de dados
        with connect_database() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO events (
                        event_id,
                        temperature,
                        humidity
                    )
                    VALUES (%s, %s, %s)
                    ON CONFLICT (event_id) DO NOTHING
                    RETURNING event_id
                    """,
                    (event_id, temperature, humidity)
                )

                inserted = cursor.fetchone()

        if inserted:
            print(f"Evento processado: {event_id}")
        else:
            print(f"Evento duplicado ignorado: {event_id}")

        # ACK somente após processamento concluído
        channel.basic_ack(
            delivery_tag=method.delivery_tag
        )

    except (ValueError, TypeError, json.JSONDecodeError) as error:
        # Registra evento inválido no banco
        try:
            try:
                invalid_event = json.loads(body)
            except (json.JSONDecodeError, UnicodeDecodeError):
                invalid_event = {"raw_payload": body.decode(
                    "utf-8", errors="replace"
                )}

            if not isinstance(invalid_event, dict):
                invalid_event = {"raw_payload": invalid_event}

            event_id = invalid_event.get("event_id")

            with connect_database() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO dead_letter_events (
                            event_id,
                            payload,
                            error_reason
                        )
                        VALUES (%s, %s, %s)
                        """,
                        (
                            event_id,
                            Json(invalid_event),
                            str(error)
                        )
                    )

            # Encaminha mensagem inválida para a DLQ
            channel.basic_publish(
                exchange="",
                routing_key=DLQ,
                body=json.dumps(invalid_event),
                properties=pika.BasicProperties(
                    delivery_mode=2,
                    content_type="application/json"
                ),
                mandatory=True
            )

            print(
                f"Evento inválido enviado para DLQ: "
                f"{event_id} - {error}"
            )

            channel.basic_ack(
                delivery_tag=method.delivery_tag
            )

        except Exception as dlq_error:
            print(f"Erro ao enviar evento para DLQ: {dlq_error}")

            channel.basic_nack(
                delivery_tag=method.delivery_tag,
                requeue=True
            )

    except Exception as error:
        print(f"Erro no processamento: {error}")

        channel.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=True
        )


def main():
    credentials = pika.PlainCredentials(
        RABBITMQ_USER,
        RABBITMQ_PASSWORD
    )

    parameters = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        credentials=credentials
    )

    connection = pika.BlockingConnection(parameters)
    channel = connection.channel()

    channel.queue_declare(
        queue=QUEUE,
        durable=True
    )

    channel.queue_declare(
        queue=DLQ,
        durable=True
    )

    channel.confirm_delivery()
    channel.basic_qos(prefetch_count=1)

    channel.basic_consume(
        queue=QUEUE,
        on_message_callback=process_event,
        auto_ack=False
    )

    print("Consumidor IoT iniciado. Aguardando eventos...")

    try:
        channel.start_consuming()

    except KeyboardInterrupt:
        print("Encerrando consumidor...")

    finally:
        if connection.is_open:
            connection.close()


if __name__ == "__main__":
    main()
