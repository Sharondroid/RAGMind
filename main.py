from fastapi import FastAPI

from fastapi import WebSocket, WebSocketDisconnect
import asyncio
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from crawler.crawl import crawl_site
from processor.dataset_builder import build_dataset
from processor.exporter import export_to_jsonl, export_to_csv

app = FastAPI(title="RAGMind AI Dataset Builder")

class ConnectionManager:
    def __init__(self):
        self.active_connections = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send(self, websocket: WebSocket, message: dict):
        await websocket.send_json(message)


manager = ConnectionManager()


@app.websocket("/ws/crawl")
async def crawl_ws(websocket: WebSocket):
    await manager.connect(websocket)

    try:
        data = await websocket.receive_json()

        url = data["url"]
        max_pages = data.get("max_pages", 10)

        pages = []
        dataset = []

        # call crawler but manually stream events
        from crawler.crawl import crawl_site

        results = crawl_site(url, max_pages=max_pages)

        for i, page in enumerate(results):

            # send node update
            await websocket.send_json({
                "type": "node",
                "url": page["url"],
                "title": page.get("title", ""),
                "status": "crawled",
                "size": page.get("content_length", 0),
                "index": i
            })

            pages.append(page)

        dataset = build_dataset(pages)

        export_to_jsonl(dataset)
        export_to_csv(dataset)

        await websocket.send_json({
            "type": "done",
            "pages_crawled": len(pages),
            "dataset_records": len(dataset),
        })

    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Serve frontend folder
app.mount("/static", StaticFiles(directory="frontend"), name="static")
@app.get("/ui")
def ui():
    return FileResponse("frontend/index.html")

current_dataset = []


@app.get("/")
def home():
    return {
        "message": "RAGMind AI Dataset Builder Running"
    }


@app.post("/crawl")
def crawl(req: CrawlRequest):

    global current_dataset

    pages = crawl_site(req.url, max_pages=req.max_pages)

    dataset = build_dataset(pages)

    current_dataset = dataset

    # EXPORT STEP
    export_to_jsonl(dataset)
    export_to_csv(dataset)

    return {
        "start_url": req.url,
        "pages_crawled": len(pages),
        "dataset_records": len(dataset),
        "exported": True,
        "data_sample": dataset[:5]
    }