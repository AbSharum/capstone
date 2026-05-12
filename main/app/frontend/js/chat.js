const Chat = (() => {
    const fab        = document.getElementById('chat-fab');
    const chatbox    = document.getElementById('chatbox');
    const closeBtn   = document.getElementById('chat-close');
    const input      = document.getElementById('chat-input');
    const sendBtn    = document.getElementById('chat-send');
    const messagesEl = document.getElementById('chat-messages');

    function open() {
        chatbox.style.transition =
            'transform 0.38s cubic-bezier(0.34, 1.56, 0.64, 1), opacity 0.25s ease';
        fab.classList.add('hidden');
        chatbox.classList.add('open');
        chatbox.setAttribute('aria-hidden', 'false');
        input.focus();
    }

    function close() {
        chatbox.style.transition =
            'transform 0.22s ease-in, opacity 0.2s ease-in';
        chatbox.classList.remove('open');
        chatbox.setAttribute('aria-hidden', 'true');
        fab.classList.remove('hidden');
    }

    function appendMessage(text, sender) {
        const el = document.createElement('div');
        el.classList.add('chat-message', `chat-message--${sender}`);
        el.textContent = text;
        messagesEl.appendChild(el);
        messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    async function send() {
        const text = input.value.trim();
        if (!text) return;
        appendMessage(text, 'user');
        input.value = '';
        appendMessage('Analyzing activity history…', 'bot');
        try {
            const res = await fetch('/api/summarize', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question: text }),
            });
            const { summary } = await res.json();
            messagesEl.lastChild.textContent = summary;
        } catch (e) {
            messagesEl.lastChild.textContent = 'Could not reach assistant.';
        }
        messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    function init() {
        fab.addEventListener('click', open);
        closeBtn.addEventListener('click', close);
        sendBtn.addEventListener('click', send);
        input.addEventListener('keydown', (e) => { if (e.key === 'Enter') send(); });
    }

    return { init };
})();
