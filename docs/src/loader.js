/* One data format for GitHub Pages and the self-contained download.
 * JSON, compressed typed arrays and compressed images stay separate.
 * The offline builder inserts inert data blocks ahead of this script.
 */
const resources = new Map();
const offlineFile = document.documentElement.hasAttribute('data-offline');
function showProgress(percent, message) {
    const amount = Math.min(100, Math.floor(percent));
    document.getElementById('track').firstElementChild.style.width = amount + '%';
    document.getElementById('status').textContent = message + '  ·  ' + amount + '%';
}

function embeddedBytes(name) {
    const block = document.getElementById('packed-' + name);
    if (!block) throw Error('文件缺少场景数据，请重新下载。');
    const text = block.textContent.trim();
    block.remove();
    if (Uint8Array.fromBase64) return Uint8Array.fromBase64(text);
    const raw = atob(text), bytes = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
    return bytes;
}

async function fetchFile(item, received, signal) {
    const url = new URL('data/' + item.file, document.baseURI);
    let problem;
    for (let attempt = 0; attempt < 3; attempt++) {
        if (signal.aborted) throw signal.reason;
        const ctl = new AbortController();
        const cancel = () => ctl.abort();
        signal.addEventListener('abort', cancel, {once:true});
        let timeout;
        const heartbeat = () => {
            clearTimeout(timeout);
            timeout = setTimeout(cancel, 35000);
        };
        heartbeat();
        try {
            const res = await fetch(url, {
                signal:ctl.signal, cache:attempt?'reload':'default', credentials:'omit'
            });
            if (!res.ok) throw Error(String(res.status));
            if (!res.body) {
                const array = new Uint8Array(await res.arrayBuffer());
                if (array.length !== item.bytes) throw Error('size');
                received(item.bytes);
                return array;
            }
            const reader = res.body.getReader(), bytes = new Uint8Array(item.bytes);
            let pos = 0;
            for (;;) {
                const {done, value} = await reader.read();
                if (done) break;
                heartbeat();
                if (pos + value.length > bytes.length) {
                    await reader.cancel();
                    throw Error('overrun');
                }
                bytes.set(value, pos);
                pos += value.length;
                received(pos);
            }
            if (pos !== bytes.length) throw Error('incomplete');
            return bytes;
        } catch (error) {
            problem = error;
        } finally {
            clearTimeout(timeout);
            signal.removeEventListener('abort', cancel);
        }
        if (attempt < 2 && !signal.aborted) {
            await new Promise(r => setTimeout(r, 450 * (attempt + 1)));
        }
    }
    console.warn(item.file, problem);
    throw Error('载入中断，请检查连接后重试。也可以先浏览相册，或下载离线版。');
}

async function loadResources() {
    const entries = Object.entries(campusAssets);
    const total = entries.reduce((n, [, v]) => n + v.bytes, 0);
    const bytes = new Map();
    const request = new AbortController();
    let loaded = 0;
    const next = async () => {
        while (entries.length && !request.signal.aborted) {
            const [name, item] = entries.shift();
            function report(size) {
                const old = bytes.get(name) || 0;
                if (size <= old) return;
                loaded += size - old;
                bytes.set(name, size);
                const msg = offlineFile ? '展开校园场景' :
                    '正在载入校园  ' + (loaded / 1e6).toFixed(1) + ' / ' + (total / 1e6).toFixed(1) + ' MB';
                showProgress(74 * loaded/total, msg);
            }
            const data = offlineFile ? embeddedBytes(name) : await fetchFile(item, report, request.signal);
            if (data.length !== item.bytes) throw Error('场景文件不完整，请重新下载。');
            resources.set(name, data);
            report(data.length);
        }
    };
    if (!offlineFile && location.protocol === 'file:') {
        throw Error('源码目录需通过 HTTP 打开。需要双击运行时，请使用离线版。');
    }
    try {
        await Promise.all(Array.from({length:5}, next));
    } catch (e) {
        request.abort();
        resources.clear();
        throw e;
    }
}

function consume(id) {
    const data = resources.get(id);
    if (!data) throw Error('缺少资源 ' + id);
    resources.delete(id);
    return data;
}

function source(id) {
    return new TextDecoder().decode(consume(id));
}

async function unpack(id) {
    const stream = new Blob([consume(id)]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Response(stream).arrayBuffer();
}

async function picture(id) {
    const data = new Blob([consume(id)], {type:'image/' + campusAssets[id].kind});
    const url = URL.createObjectURL(data);
    try {
        const img = new Image();
        img.src = url;
        await img.decode();
        return img;
    } finally {
        URL.revokeObjectURL(url);
    }
}
