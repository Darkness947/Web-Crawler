document.addEventListener('DOMContentLoaded', () => {
    const startBtn = document.getElementById('start-btn');
    const stopBtn = document.getElementById('stop-btn');
    const logWindow = document.getElementById('log-window');
    const statusBadge = document.getElementById('status-badge');
    const statusText = document.getElementById('stat-status');
    const pagesCount = document.getElementById('stat-pages');
    const linksCount = document.getElementById('stat-links');

    // Stats
    let pages = 0;
    let links = 0;

    // Log Stream
    const eventSource = new EventSource('/stream');

    eventSource.onmessage = function (event) {
        const msg = event.data;
        if (msg === 'HB') return; // Ignore Heartbeat

        // Append Log
        const line = document.createElement('div');
        line.classList.add('log-line');

        // Colorize based on content (Simple heuristic)
        if (msg.includes('ERROR') || msg.includes('CRITICAL')) line.classList.add('error');
        else if (msg.includes('WARNING')) line.classList.add('warning');
        else if (msg.includes('Fetching')) line.classList.add('info');
        else line.classList.add('system');

        line.textContent = msg;
        logWindow.appendChild(line);
        logWindow.scrollTop = logWindow.scrollHeight;

        // Parse Stats from Logs (Regex Hack to avoid complex API for now)
        // Ideally the backend sends a separate event type for stats.
        // Log example: "[INFO] Fetching: http://..." 
        if (msg.includes('Fetched') || msg.includes('Fetching')) {
            // Approximation
            pages++;
            pagesCount.textContent = pages;
        }
        if (msg.includes('Queued')) {
            // Log: "Queued 5 new links"
            const match = msg.match(/Queued (\d+) new links/);
            if (match) {
                links += parseInt(match[1]);
                linksCount.textContent = links;
            }
        }
    };

    // Controls
    document.getElementById('crawl-form').addEventListener('submit', async (e) => {
        e.preventDefault();

        const url = document.getElementById('url').value;
        const depth = document.getElementById('depth').value;
        const delay = document.getElementById('delay').value;

        // UI Update
        startBtn.disabled = true;
        stopBtn.disabled = false;
        statusBadge.textContent = "ACTIVE";
        statusBadge.style.color = "#05ff00";
        statusBadge.style.borderColor = "#05ff00";
        statusText.textContent = "CRAWLING";
        pages = 0; links = 0;
        pagesCount.textContent = "0";
        linksCount.textContent = "0";

        try {
            const resp = await fetch('/api/start', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url, depth, delay })
            });
            const data = await resp.json();
            if (data.status === 'error') {
                alert(data.message);
                resetUI();
            }
        } catch (err) {
            console.error(err);
            alert("Failed to contact server");
            resetUI();
        }
    });

    stopBtn.addEventListener('click', async () => {
        try {
            await fetch('/api/stop', { method: 'POST' });
            alert("Stop Signal Sent. The crawler will halt after current tasks.");
            resetUI();
        } catch (err) {
            console.error(err);
        }
    });

    document.getElementById('clear-log').addEventListener('click', () => {
        logWindow.innerHTML = '';
    });

    function resetUI() {
        startBtn.disabled = false;
        stopBtn.disabled = true;
        statusBadge.textContent = "STANDBY";
        statusBadge.style.color = ""; // reset
        statusBadge.style.borderColor = "";
        statusText.textContent = "IDLE";
    }
});
