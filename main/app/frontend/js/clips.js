const Clips = (() => {
    const fab      = document.getElementById('clips-fab');
    const panel    = document.getElementById('clips-panel');
    const closeBtn = document.getElementById('clips-close');
    const clearBtn = document.getElementById('clips-clear');
    const list     = document.getElementById('clips-list');
    const badge    = document.getElementById('clips-badge');
    let knownCount = 0;

    function open() {
        panel.classList.add('open');
        panel.setAttribute('aria-hidden', 'false');
        badge.classList.add('d-none');
        load();
    }

    function close() {
        panel.classList.remove('open');
        panel.setAttribute('aria-hidden', 'true');
    }

    async function load() {
        try {
            const res  = await fetch('/api/clips');
            const { clips } = await res.json();
            render(clips);
            if (clips.length > knownCount && !panel.classList.contains('open')) {
                badge.textContent = clips.length - knownCount;
                badge.classList.remove('d-none');
            }
            knownCount = clips.length;
        } catch (e) {
            console.error('[Clips]', e);
        }
    }

    function render(clips) {
        if (clips.length === 0) {
            list.innerHTML = '<p class="clips-empty">No clips recorded yet.</p>';
            return;
        }
        list.innerHTML = clips.map(c => `
            <div class="clip-item">
                <video class="clip-video" src="/api/clips/file/${c.filename}" controls preload="none"></video>
                <div class="clip-meta">
                    <div class="clip-timestamp">${new Date(c.timestamp).toLocaleString()}</div>
                    <div class="clip-objects">
                        ${c.objects.map(o => `<span class="clip-tag">${o}</span>`).join('')}
                    </div>
                    <p class="clip-description">${c.description}</p>
                </div>
            </div>
        `).join('');
    }

    async function clearAll() {
        if (!confirm('Delete all recorded clips?')) return;
        await fetch('/api/clips', { method: 'DELETE' });
        knownCount = 0;
        badge.classList.add('d-none');
        render([]);
    }

    function init() {
        fab.addEventListener('click', open);
        closeBtn.addEventListener('click', close);
        clearBtn.addEventListener('click', clearAll);
        setInterval(load, 15000);
    }

    return { init };
})();
