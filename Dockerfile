# Recommendation service. Data is mounted at run time, never baked into the image.
FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY reports/evaluation_results.json ./reports/
RUN useradd --create-home service
USER service
ENV BRIGHTNEST_HOST=0.0.0.0
# Plain HTTP inside the container: publish only to 127.0.0.1 or put an HTTPS proxy in front.
ENV BRIGHTNEST_ALLOW_HTTP=yes
EXPOSE 8600
HEALTHCHECK --interval=30s --start-period=120s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8600/health')"
CMD ["python", "-m", "src.service"]
