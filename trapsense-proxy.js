
const http = require("http");

const LISTEN_HOST = "192.168.56.1";
const LISTEN_PORT = 8080;

const BACKEND_HOST = "172.24.71.80";
const BACKEND_PORT = 8080;

const server = http.createServer((req, res) => {
    // Capture the original client IP
    const rawClientIp = req.socket.remoteAddress || "";

    // Convert IPv4-mapped IPv6 addresses to normal IPv4
    const clientIp = rawClientIp.startsWith("::ffff:")
        ? rawClientIp.slice(7)
        : rawClientIp;

    console.log(`[TRAPSENSE] ${clientIp} ${req.method} ${req.url}`);

    // Forward request headers to the backend
    const headers = {
        ...req.headers,
        "x-forwarded-for": clientIp,
        "x-real-ip": clientIp,
        host: req.headers.host || `${BACKEND_HOST}:${BACKEND_PORT}`
    };

    const proxyReq = http.request({
        hostname: BACKEND_HOST,
        port: BACKEND_PORT,
        path: req.url,
        method: req.method,
        headers: headers
    }, (proxyRes) => {
        res.writeHead(proxyRes.statusCode, proxyRes.headers);
        proxyRes.pipe(res);
    });

    proxyReq.on("error", (err) => {
        console.error("[TRAPSENSE] Backend connection error:", err.message);

        if (!res.headersSent) {
            res.writeHead(502, {
                "Content-Type": "text/plain"
            });
        }

        res.end("TRAPSENSE backend unavailable");
    });

    req.on("error", (err) => {
        console.error("[TRAPSENSE] Client request error:", err.message);
        proxyReq.destroy();
    });

    req.pipe(proxyReq);
});

server.on("error", (err) => {
    console.error("[TRAPSENSE] Proxy server error:", err.message);
});

server.listen(LISTEN_PORT, LISTEN_HOST, () => {
    console.log("====================================");
    console.log("TRAPSENSE Reverse Proxy Started");
    console.log(`Listening: ${LISTEN_HOST}:${LISTEN_PORT}`);
    console.log(`Backend:   ${BACKEND_HOST}:${BACKEND_PORT}`);
    console.log("====================================");
});
