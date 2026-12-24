
import os
import math
import psycopg2

from flask import Flask, request, jsonify, render_template


def get_db_connection():
    # Conexão com Neon no ambiente de produção
    database_url = os.getenv("DATABASE_URL")

    if database_url:
        return psycopg2.connect(
            database_url,
            sslmode="require"
        )

    # Conexão com PostgreSQL local via Docker Compose
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        database=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD")
    )


def create_app():
    app = Flask(__name__)

    # Dashboard principal
    @app.route("/")
    def dashboard():
        return render_template("dashboard.html")

    # Verificação da API
    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "online",
            "service": "IoT Cloud AI",
            "matricula": "7672"
        }), 200

    # Recebimento e validação de eventos
    @app.route("/events", methods=["POST"])
    def receive_event():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "JSON inválido"}), 400

        required = ["event_id", "temperature", "humidity"]

        for field in required:
            if field not in data:
                return jsonify({
                    "error": f"Campo obrigatório ausente: {field}"
                }), 400

        event_id = data["event_id"]
        temperature = data["temperature"]
        humidity = data["humidity"]

        if not isinstance(event_id, str) or not event_id.strip():
            return jsonify({"error": "event_id inválido"}), 400

        if len(event_id) > 100:
            return jsonify({"error": "event_id muito longo"}), 400

        if (
            isinstance(temperature, bool)
            or not isinstance(temperature, (int, float))
            or not math.isfinite(temperature)
        ):
            return jsonify({"error": "Temperatura inválida"}), 400

        if (
            isinstance(humidity, bool)
            or not isinstance(humidity, (int, float))
            or not math.isfinite(humidity)
        ):
            return jsonify({"error": "Umidade inválida"}), 400

        if not -50 <= temperature <= 100:
            return jsonify({
                "error": "Temperatura fora do intervalo"
            }), 400

        if not 0 <= humidity <= 100:
            return jsonify({
                "error": "Umidade fora do intervalo"
            }), 400

        try:
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO events
                        (event_id, temperature, humidity)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (event_id) DO NOTHING
                        RETURNING event_id
                        """,
                        (event_id, temperature, humidity)
                    )

                    inserted = cursor.fetchone()

            if inserted:
                return jsonify({
                    "message": "Evento armazenado com sucesso",
                    "event_id": event_id
                }), 201

            return jsonify({
                "message": "Evento duplicado ignorado",
                "event_id": event_id
            }), 200

        except psycopg2.Error:
            app.logger.exception("Erro ao acessar PostgreSQL")

            return jsonify({
                "error": "Erro interno ao armazenar evento"
            }), 500

    # Resumo dos dados dos sensores
    @app.route("/summary", methods=["GET"])
    def summary():
        try:
            with get_db_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT COUNT(*),
                               COALESCE(AVG(temperature), 0),
                               COALESCE(AVG(humidity), 0)
                        FROM events
                        """
                    )

                    total, avg_temperature, avg_humidity = cursor.fetchone()

            return jsonify({
                "total_events": total,
                "average_temperature": float(avg_temperature),
                "average_humidity": float(avg_humidity)
            }), 200

        except psycopg2.Error:
            app.logger.exception("Erro ao consultar PostgreSQL")

            return jsonify({
                "error": "Erro ao consultar os eventos"
            }), 500

    return app
