FROM postgres:15-alpine

ENV POSTGRES_DB=taskdb
ENV POSTGRES_USER=taskuser
ENV POSTGRES_PASSWORD=taskpass

COPY init.sql /docker-entrypoint-initdb.d/init.sql

EXPOSE 5432

HEALTHCHECK --interval=10s --timeout=5s --retries=5 --start-period=20s \
  CMD pg_isready -U taskuser -d taskdb
