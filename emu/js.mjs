const list = await (await fetch("http://127.0.0.1:9333/json")).json();
const p = list.find((x) => x.type === "page"); const ws = new WebSocket(p.webSocketDebuggerUrl);
ws.onopen = () => ws.send(JSON.stringify({ id: 1, method: "Runtime.evaluate", params: { expression: process.argv[2], awaitPromise: true, userGesture: true, returnByValue: true } }));
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id === 1) { console.log("js:", JSON.stringify(d.result.result?.value ?? d.result)); process.exit(0); } };
setTimeout(() => { console.log("js: timeout"); process.exit(1); }, 8000);
