
FROM python:3.12-slim

# Evita arquivos .pyc e mantém logs visíveis
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Instala as dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia os arquivos da aplicação
COPY app/ ./app/
COPY run.py .
COPY iot/ ./iot/

# Cria usuário sem privilégios administrativos
RUN useradd --create-home appuser \
    && chown -R appuser:appuser /app

# Executa como usuário não-root
USER appuser

EXPOSE 8080

# Inicia a API com Gunicorn
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 2 run:app"]
