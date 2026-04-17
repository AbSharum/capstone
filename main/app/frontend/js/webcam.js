const Webcam = (() => {
    const videoEl = document.getElementById('webcam-feed');
    const errorEl = document.getElementById('feed-error');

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
        } catch (err) {
            console.error('[Webcam]', err);
            showError();
        }
    }

    function showError() {
        videoEl.classList.add('d-none');
        errorEl.classList.remove('d-none');
    }

    return { init };
})();
