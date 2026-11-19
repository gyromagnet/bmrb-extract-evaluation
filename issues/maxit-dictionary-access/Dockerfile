# Isolated POSIX permissions demonstration, not a full MAXIT image.
FROM alpine:3.20
RUN mkdir -p /opt/maxit/data/binary \
    && printf 'dummy dictionary\n' > /opt/maxit/data/binary/ndb_tokens.odb \
    && chmod -R 644 /opt/maxit/data/binary
USER 10001:10001
CMD ["sh", "-c", "cat /opt/maxit/data/binary/ndb_tokens.odb"]
