"""Entry point for the local RoadShield HTTP dashboard."""
from roadshield.api import Handler
from http.server import ThreadingHTTPServer

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()

