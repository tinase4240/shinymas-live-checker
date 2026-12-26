"use strict";

// オフライン対応。通信できるときは必ず最新を取り、つながらない・遅いときだけ保存済みを返す。
// 保存内容は表示のたびに更新されるので、サイトを更新してもこのファイルを変える必要はない。
// FILES に無いファイルは保存しない。表示に必要なファイルを増やしたらここにも足す。
const PREFIX = "shinymas-live-checker-";   // キャッシュは同じ github.io の他サイトと共有なので、名前で区別する
const CACHE = PREFIX + "v1";
const TIMEOUT = 4000;                       // 電波が弱いときに待つ上限（ミリ秒）
const SLOW_FOR = 30000;                     // 一度待たされたら、この間は待たずに保存済みを返す（ファイルごとに待つのを防ぐ）
let slowUntil = 0;
const FILES = [
    "./", "css/style.css", "js/script.js", "data/lives.json", "data/songs.json",
    "manifest.json", "icons/icon-180.png", "icons/icon-192.png", "icons/icon-512.png",
];
const HOME = new URL("./", self.location).href;
const URLS = new Set(FILES.map(f => new URL(f, self.location).href));

self.addEventListener("install", e => {
    e.waitUntil(caches.open(CACHE)
        .then(c => c.addAll([...URLS].map(u => new Request(u, { cache: "no-cache" }))))
        .then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
    e.waitUntil(caches.keys()
        .then(keys => Promise.all(keys.filter(k => k.startsWith(PREFIX) && k !== CACHE).map(k => caches.delete(k))))
        .then(() => self.clients.claim()));
});

self.addEventListener("fetch", e => {
    if (e.request.method !== "GET") return;
    const url = new URL(e.request.url);
    let key = url.origin + url.pathname;
    if (key === HOME + "index.html") key = HOME;
    if (!URLS.has(key)) return;

    // no-cache: ブラウザの一時保存（GitHub Pages は10分）を使わず、更新がないかサーバーに確かめる
    const fresh = fetch(key, { cache: "no-cache" });
    e.waitUntil(fresh.then(async res => {
        slowUntil = 0;
        if (!res.ok) return;
        const copy = res.clone();
        await (await caches.open(CACHE)).put(key, copy);
    }).catch(() => { /* オフライン。保存済みのまま */ }));
    e.respondWith(respond(key, fresh));
});

async function respond(key, fresh) {
    const saved = await (await caches.open(CACHE)).match(key);
    if (!saved) return fresh;
    if (Date.now() < slowUntil) return saved;
    const timeout = new Promise(resolve => setTimeout(() => resolve("timeout"), TIMEOUT));
    const res = await Promise.race([fresh.catch(() => null), timeout]);
    if (res === "timeout") slowUntil = Date.now() + SLOW_FOR;
    return res && res.ok ? res : saved;
}
