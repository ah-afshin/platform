FROM platform-local/ubuntu-base:24.04.5

RUN printf '#!/bin/sh\nexit 101\n' >/usr/sbin/policy-rc.d \
    && chmod 755 /usr/sbin/policy-rc.d \
    && apt-get update -o Acquire::Languages=none \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends postgresql-common
RUN sed -i 's/^#create_main_cluster = true$/create_main_cluster = false/' /etc/postgresql-common/createcluster.conf \
    && grep -qx 'create_main_cluster = false' /etc/postgresql-common/createcluster.conf \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends postgresql-16 \
    && rm -rf /var/lib/apt/lists/*

ENV PATH=/usr/lib/postgresql/16/bin:$PATH
COPY --chmod=755 infrastructure/postgres/entrypoint.sh /usr/local/bin/platform-postgres
ENTRYPOINT ["/usr/local/bin/platform-postgres"]
