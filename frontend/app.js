let ws;

function log(msg) {
    document.getElementById("logs").innerText += msg + "\n";
}

function addNode(node) {

    const graph = document.getElementById("graph");

    const div = document.createElement("div");

    div.className = "node";

    div.innerHTML = `
        <div class="url">${node.url}</div>
        <div class="meta">
            size: ${node.size || 0} chars
        </div>
    `;

    graph.appendChild(div);
}

function startCrawl() {

    const url = document.getElementById("url").value;
    const pages = document.getElementById("pages").value;

    ws = new WebSocket("ws://127.0.0.1:8000/ws/crawl");

    ws.onopen = () => {
        log("Connected...");
        ws.send(JSON.stringify({ url, max_pages: parseInt(pages) }));
    };

    ws.onmessage = (event) => {

        const data = JSON.parse(event.data);

        if (data.type === "node") {

            addNode(data);

            document.getElementById("status").innerText = "Crawling...";
            document.getElementById("pages").innerText =
                parseInt(document.getElementById("pages").innerText || 0) + 1;
        }

        if (data.type === "done") {
            document.getElementById("status").innerText = "Done";
            document.getElementById("dataset").innerText = data.dataset_records;

            log("Crawl complete");
        }
    };
}