FROM debian:trixie-slim AS core
RUN apt-get update -qq \
    && apt-get install -y -qq --no-install-recommends openssl python3 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /lab
COPY lab.py discover.py inventory.csv OBSERVATIONS_TEMPLATE.md ./
COPY sample-code/ ./sample-code/
ENTRYPOINT ["python3", "lab.py", "--output", "/results"]

FROM debian:trixie-slim AS oqs-build
RUN apt-get update -qq \
    && apt-get install -y -qq --no-install-recommends ca-certificates curl build-essential cmake ninja-build \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /build
# liboqs 0.17.0, pinned to the published release commit and archive hash.
RUN curl --fail --silent --show-error --location \
      https://codeload.github.com/open-quantum-safe/liboqs/tar.gz/53cad902c0e2b9104de2497c0cf2c86d1f6a2b83 \
      --output liboqs.tar.gz \
    && echo '9efcddba2df9a0e8af9fc2c840a152a501cb1bb8b3bc271aa437bddee5ae0200  liboqs.tar.gz' | sha256sum --check \
    && mkdir liboqs \
    && tar -xzf liboqs.tar.gz -C liboqs --strip-components=1 \
    && cmake -S liboqs -B output -G Ninja -DCMAKE_BUILD_TYPE=Release \
         -DOQS_BUILD_ONLY_LIB=ON -DOQS_USE_OPENSSL=OFF \
         '-DOQS_MINIMAL_BUILD=KEM_ml_kem_768;SIG_ml_dsa_65' \
    && cmake --build output --parallel 4
COPY oqs_demo.c .
RUN cc -std=c11 -Wall -Wextra -Werror -Ioutput/include oqs_demo.c output/lib/liboqs.a -pthread -o /build/oqs-demo

FROM debian:trixie-slim AS oqs
COPY --from=oqs-build /build/oqs-demo /usr/local/bin/oqs-demo
ENTRYPOINT ["/usr/local/bin/oqs-demo"]
