FROM python:3.12-slim
WORKDIR /srv
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /usr/local/bin/uv
COPY pyproject.toml ./
RUN uv pip install --system -r pyproject.toml
COPY docai ./docai
COPY knowledge ./knowledge
COPY apps/api ./apps/api
ENV PYTHONPATH=/srv/docai:/srv/knowledge:/srv/apps/api
WORKDIR /srv/apps/api
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
