# VM Operator 1.10.0 from the vendor's source, unchanged. The vendor publishes no image.
#   docker build -t registry.example.com/vm-operator:v1.10.0 image/
# Go builds for the other processor type by itself, so this stage always runs on the builder's own.
FROM --platform=$BUILDPLATFORM docker.io/library/golang:1.25.5-bookworm@sha256:d9132cce84391efab786495288756d60e1da215b1f94e87860aeefc3d4c45b6d AS build
# The commit of the tag v1.10.0. A tag can move, a commit can't.
ARG COMMIT=770055883feb2b4f250f6da15fbc53543af5d638
ARG VERSION=v1.10.0
ARG TARGETOS TARGETARCH
WORKDIR /src
RUN git init -q . \
 && git fetch -q --depth 1 https://github.com/vmware-tanzu/vm-operator "$COMMIT" \
 && git checkout -q FETCH_HEAD \
 && test "$(git rev-parse HEAD)" = "$COMMIT"
RUN CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build -trimpath -ldflags "-s -w -X github.com/vmware-tanzu/vm-operator/pkg.BuildVersion=$VERSION" -o /out/manager .

FROM gcr.io/distroless/static-debian12:nonroot@sha256:afa5c872c891853ca7fcf1f12c3edb23f7eeef36189728842dd51042ff57f7ab
LABEL org.opencontainers.image.source="https://github.com/vmware-tanzu/vm-operator" \
      org.opencontainers.image.version="v1.10.0" \
      org.opencontainers.image.licenses="Apache-2.0" \
      org.opencontainers.image.description="VM Operator, built from the vendor's source without changes. Not published or supported by the vendor."
COPY --from=build /out/manager /manager
# The licence asks that both go with every copy.
COPY --from=build /src/LICENSE.txt /src/NOTICE.txt /licenses/
USER 65534:65534
ENTRYPOINT ["/manager"]
