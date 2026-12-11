# YT API DLP

Authenticated FastAPI metadata and media URL extraction for content you own or have permission to access. No media is stored. URLs may expire or be IP-bound; cloud extraction may fail.

## Docker

    docker build -t ytapidlp .
    docker run --rm -p 8000:8000 -e API_KEY=replace-with-a-long-random-secret ytapidlp

## Render

Create a Docker Web Service from this repository, choose Free if available, and set API_KEY to a strong secret. Health check: /. API docs: /docs. No deployment is performed by this repository alone.

## API

POST /extract with header X-API-Key and JSON body:

    {"url":"https://www.youtube.com/watch?v=VIDEO_ID","format":"combined"}

Formats: combined, video, audio, separate. Combined is not always available. Separate returns two streams. Expiration is Unix seconds when present.

In n8n use an HTTP Request node with POST, JSON body and the API key stored as a credential. Do not expose the key in browser code. Add rate limits at your gateway before public deployment.
