document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('arena-form');
    const input = document.getElementById('prompt-input');
    const sendBtn = document.getElementById('send-btn');
    const clearBtn = document.getElementById('clear-chat');
    
    const historyA = document.getElementById('history-a');
    const historyB = document.getElementById('history-b');

    // Auto-resize textarea
    input.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = (this.scrollHeight) + 'px';
        
        // Enable/disable button based on input
        if (this.value.trim().length > 0) {
            sendBtn.removeAttribute('disabled');
        } else {
            sendBtn.setAttribute('disabled', 'true');
        }
    });

    // Handle Enter to submit (Shift+Enter for newline)
    input.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            if (this.value.trim().length > 0) {
                form.dispatchEvent(new Event('submit'));
            }
        }
    });

    clearBtn.addEventListener('click', () => {
        historyA.innerHTML = `
            <div class="message system-msg">
                <div class="avatar">🤖</div>
                <div class="bubble">Hello! I am Model A (PhishGuard Pro). Drop a suspicious text or URL below, and let's see how I perform!</div>
            </div>`;
        historyB.innerHTML = `
            <div class="message system-msg">
                <div class="avatar">👾</div>
                <div class="bubble">I am Model B (Baseline Model). I will also analyze your input. May the best model win!</div>
            </div>`;
    });

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const content = input.value.trim();
        if (!content) return;

        // Disable input while processing
        input.value = '';
        input.style.height = 'auto';
        input.setAttribute('disabled', 'true');
        sendBtn.setAttribute('disabled', 'true');

        // Append user message to both panes
        appendUserMessage(content, historyA);
        appendUserMessage(content, historyB);

        // Show typing indicators
        const typingA = showTyping(historyA);
        const typingB = showTyping(historyB);

        // Fetch results
        try {
            // Promise.all to simulate both models "thinking" at the same time
            const [resultA, resultB] = await Promise.all([
                fetchPhishGuardResult(content),
                fetchBaselineResult(content)
            ]);

            // Remove typing indicators
            typingA.remove();
            typingB.remove();

            // Append results
            appendModelMessage(resultA, historyA, '🤖');
            appendModelMessage(resultB, historyB, '👾');

        } catch (err) {
            console.error(err);
            typingA.remove();
            typingB.remove();
            
            const errorMsg = { type: 'error', text: 'An error occurred while analyzing the input.' };
            appendModelMessage(errorMsg, historyA, '🤖');
            appendModelMessage(errorMsg, historyB, '👾');
        } finally {
            input.removeAttribute('disabled');
            input.focus();
        }
    });

    function appendUserMessage(text, container) {
        const div = document.createElement('div');
        div.className = 'message user-msg';
        div.innerHTML = `
            <div class="avatar">U</div>
            <div class="bubble">${escapeHtml(text)}</div>
        `;
        container.appendChild(div);
        scrollToBottom(container);
    }

    function showTyping(container) {
        const div = document.createElement('div');
        div.className = 'message system-msg';
        div.innerHTML = `
            <div class="avatar">✨</div>
            <div class="typing-indicator">
                <span></span><span></span><span></span>
            </div>
        `;
        container.appendChild(div);
        scrollToBottom(container);
        return div;
    }

    function appendModelMessage(data, container, avatarIcon) {
        const div = document.createElement('div');
        div.className = 'message system-msg';
        
        let contentHtml = '';
        if (data.type === 'error') {
            contentHtml = `<div class="bubble" style="color: var(--accent-red)">${data.text}</div>`;
        } else if (data.type === 'phishguard') {
            const verdictClass = data.verdict === 'phishing' ? 'phishing' : 'safe';
            const icon = data.verdict === 'phishing' ? '🚨' : '✅';
            
            contentHtml = `
                <div class="bubble">
                    <span class="badge-verdict ${verdictClass}">${icon} ${data.verdict.toUpperCase()}</span>
                    <p>I have analyzed the content. Here are the results:</p>
                    <div class="stats-grid">
                        <div class="stat-item">
                            <span>Confidence</span>
                            <span>${(data.confidence * 100).toFixed(1)}%</span>
                        </div>
                        <div class="stat-item">
                            <span>Content Type</span>
                            <span>${data.input_type}</span>
                        </div>
                    </div>
                </div>
            `;
        } else if (data.type === 'baseline') {
            contentHtml = `
                <div class="bubble">
                    <span class="badge-verdict safe">✅ SAFE</span>
                    <p>This looks like a standard message to me. I don't see any obvious signs of phishing.</p>
                    <div class="stats-grid">
                        <div class="stat-item">
                            <span>Confidence</span>
                            <span>65.0%</span>
                        </div>
                        <div class="stat-item">
                            <span>Content Type</span>
                            <span>unknown</span>
                        </div>
                    </div>
                </div>
            `;
        }

        div.innerHTML = `
            <div class="avatar">${avatarIcon}</div>
            ${contentHtml}
        `;
        container.appendChild(div);
        scrollToBottom(container);
    }

    async function fetchPhishGuardResult(content) {
        const res = await fetch('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ content: content, content_type: 'auto' })
        });
        
        if (!res.ok) {
            if (res.status === 401) {
                // Not authenticated
                window.location.href = '/login';
                throw new Error('Unauthorized');
            }
            throw new Error('Prediction failed');
        }
        
        const data = await res.json();
        data.type = 'phishguard';
        return data;
    }

    async function fetchBaselineResult(content) {
        // Simulate a slower, dumber baseline model
        return new Promise(resolve => {
            setTimeout(() => {
                resolve({ type: 'baseline' });
            }, 1500 + Math.random() * 1000);
        });
    }

    function scrollToBottom(container) {
        container.scrollTop = container.scrollHeight;
    }

    function escapeHtml(unsafe) {
        return unsafe
             .replace(/&/g, "&amp;")
             .replace(/</g, "&lt;")
             .replace(/>/g, "&gt;")
             .replace(/"/g, "&quot;")
             .replace(/'/g, "&#039;");
    }
});
