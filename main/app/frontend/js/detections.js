const Detections = (() => {
    const panel = document.getElementById('detection-list');

    function update(detections) {
        panel.innerHTML = '';
        detections.forEach(({ label, confidence }) => {
            const el = document.createElement('div');
            el.className = 'detection-item';
            el.innerHTML =
                `<span class="detection-label">${label}</span>` +
                `<span class="detection-conf">${Math.round(confidence * 100)}%</span>`;
            panel.appendChild(el);
        });
    }

    return { update };
})();
