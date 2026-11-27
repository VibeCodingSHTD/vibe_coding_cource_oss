# Build the MkDocs site.
FROM python:3.12-slim AS build

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY mkdocs.yml ./
COPY docs/coursewares ./docs/coursewares

RUN test -s docs/coursewares/week3/course.md

# --site-dir overrides site_dir: site from mkdocs.yml so the output is easy to copy.
RUN mkdocs build --clean --site-dir out

# Serve the generated static site.
FROM nginx:stable-alpine

COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /build/out /usr/share/nginx/html

EXPOSE 80
