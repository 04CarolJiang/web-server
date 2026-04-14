# Multi-thread Web Server

## Requirements
- Python 3.6+

## How to run
1. Clone this repository.
2. Put your web files inside `www/` folder.
3. Run `python server.py`.
4. Open browser and visit `http://127.0.0.1:8080/`.

## Supported features
- GET and HEAD methods
- 200, 400, 403, 404, 304 status codes
- Last-Modified and If-Modified-Since
- Persistent connection (keep-alive)
- Multi-threading
- Logging