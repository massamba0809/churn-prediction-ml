# Image de l'application Churn Radar
#   docker build -t churn-radar .
#   docker run -p 8501:8501 -v "$(pwd)/data/raw:/app/data/raw:ro" churn-radar
# Les donnees brutes ne sont pas copiees dans l'image (licence non libre) : sans le volume,
# les pages Client, Portefeuille (import CSV) et Modele fonctionnent ; Pilotage demande le jeu de demonstration.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY app/requirements.txt app/requirements.txt
RUN pip install -r app/requirements.txt

COPY .streamlit .streamlit
COPY src src
COPY app app
COPY models models
COPY reports/*.csv reports/

RUN useradd --create-home --uid 1000 appuser && mkdir -p data/raw && chown -R appuser /app
USER appuser

EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"

CMD ["streamlit", "run", "app/streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
