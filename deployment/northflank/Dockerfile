FROM node:24-bookworm-slim@sha256:e0e989b967dacc279681ed81774b2ce9eeebbb0efb8e0c427573235bebf1eda1 AS frontend
WORKDIR /workspace/extended/frontend
COPY extended/frontend/package.json extended/frontend/package-lock.json ./
RUN npm ci
COPY extended/frontend/ ./
RUN npm run build

FROM maven:3.9-eclipse-temurin-21@sha256:80034909d9a9f0b89d3d2c583f07f3b7650309bc4e6b886ad5b860b9e1bfa439 AS backend
WORKDIR /workspace
COPY extended/backend/pom.xml extended/backend/pom.xml
COPY extended/backend/src/ extended/backend/src/
COPY --from=frontend /workspace/extended/frontend/dist/ extended/frontend/dist/
RUN mvn -B -f extended/backend/pom.xml -DskipTests clean package

FROM eclipse-temurin:21-jre@sha256:4a2ba00e587a149f39b98bf24f1bb674f21de1b5619947e274938b7afa2a697e
WORKDIR /app
ARG SOURCE_COMMIT
LABEL org.opencontainers.image.revision=$SOURCE_COMMIT
COPY --from=backend /workspace/extended/backend/target/extended-backend-0.1.0-SNAPSHOT.jar app.jar
USER 10001:10001
EXPOSE 8085
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
