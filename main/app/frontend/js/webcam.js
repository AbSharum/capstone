const Webcam = (() => {
    const videoEl = document.getElementById('webcam-feed');
    const errorEl = document.getElementById('feed-error');
    const recEl   = document.getElementById('rec-indicator');
    const canvas  = document.createElement('canvas');
    let detecting = false;

    async function init() {
        if (!navigator.mediaDevices?.getUserMedia) {
            showError();
            return;
        }
        try {
            const stream = await navigator.mediaDevices.getUserMedia({
                video: { width: { ideal: 1920 }, height: { ideal: 1080 } },
                audio: false,
            });
            videoEl.srcObject = stream;
            videoEl.addEventListener('loadeddata', startDetection);
        } catch (err) {
            console.error('[Webcam]', err);
            showError();
        }
    }

    function captureFrame() {
        canvas.width  = videoEl.videoWidth;
        canvas.height = videoEl.videoHeight;
        canvas.getContext('2d').drawImage(videoEl, 0, 0);
        return canvas.toDataURL('image/jpeg', 0.8);
    }

    async function runDetection() {
        if (detecting || videoEl.readyState < 2) return;
        detecting = true;
        try {
            const res = await fetch('/api/detect', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ image: captureFrame() }),
            });
            const { detections, recording } = await res.json();
            Detections.update(detections);
            recEl.classList.toggle('d-none', !recording);
        } catch (e) {
            console.error('[Detect]', e);
        } finally {
            detecting = false;
        }
    }

    function startDetection() {
        setInterval(runDetection, 500);
    }

    function showError() {
        videoEl.classList.add('d-none');
        errorEl.classList.remove('d-none');
    }

    return { init };
})();
