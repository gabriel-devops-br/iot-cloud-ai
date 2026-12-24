import json
import os
import time

import pika


credentials = pika.PlainCredentials(
    os.getenv("RABBITMQ_USER"),
    os.getenv("RABBITMQ_PASSWORD")
)

parameters = pika.ConnectionParameters(
    host=os.getenv("RABBITMQ_HOST", "localhost"),
    credentials=credentials
)

connection = pika.BlockingConnection(parameters)
channel = connection.channel()

channel.queue_declare(queue="iot_events", durable=True)

events = [
    {
        "event_id": "sensor-7672-001",
        "temperature": 28.5,
        "humidity": 65
    },
    {
        "event_id": "sensor-7672-001",
        "temperature": 28.5,
        "humidity": 65
    },
    {
        "event_id": "sensor-7672-002",
        "temperature": 150,
        "humidity": 65
    },
    {
        "event_id": "sensor-7672-003",
        "temperature": 26.8,
        "humidity": 70
    }
]

for event in events:
    channel.basic_publish(
        exchange="",
        routing_key="iot_events",
        body=json.dumps(event),
        properties=pika.BasicProperties(
            delivery_mode=2,
            content_type="application/json"
        )
    )

    print(f"Evento enviado: {event}")
    time.sleep(1)

connection.close()

print("Simulação concluída.")
