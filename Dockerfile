FROM python:3.12 as builder

WORKDIR /app

RUN pip install poetry

RUN poetry config virtualenvs.create false

COPY pyproject.toml poetry.lock ./

RUN poetry install --without dev --no-interaction --no-ansi --no-root


FROM python:3.12-slim

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages

COPY server ./server
COPY client ./client

EXPOSE 8888

CMD ["python", "-m", "server"]