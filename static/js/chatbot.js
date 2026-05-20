/* ============================================================
   chatbot.js — CGD Help Desk AI Chatbot
   Air University Islamabad
   ============================================================ */

(function () {
  'use strict';

  // ── DOM references ──────────────────────────────────────────
  const messagesContainer = document.getElementById('messagesContainer');
  const userInput         = document.getElementById('userInput');
  const sendBtn           = document.getElementById('sendBtn');
  const charCount         = document.getElementById('charCount');
  const headerStatus      = document.getElementById('headerStatus');
  const annBanner         = document.getElementById('annBanner');
  const annText           = document.getElementById('annText');
  const themeToggle       = document.getElementById('themeToggle');
  const themeIcon         = document.getElementById('themeIcon');
  const clearChatBtn      = document.getElementById('clearChat');
  const openSidebarBtn    = document.getElementById('openSidebar');
  const closeSidebarBtn   = document.getElementById('closeSidebar');
  const chatSidebar       = document.getElementById('chatSidebar');

  // ── State ────────────────────────────────────────────────────
  let isWaiting = false;
  let theme     = localStorage.getItem('cgd-theme') || 'dark';
  let annIndex  = 0;
  let announcements = [];

  // ── Init ─────────────────────────────────────────────────────
  function init() {
    applyTheme(theme);
    loadAnnouncements();
    bindEvents();
    userInput.focus();
  }

  // ── Theme ────────────────────────────────────────────────────
  function applyTheme(t) {
    theme = t;
    document.body.setAttribute('data-theme', t);
    if (themeIcon) themeIcon.className = t === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
    localStorage.setItem('cgd-theme', t);
  }

  // ── Announcements ────────────────────────────────────────────
  function loadAnnouncements() {
    fetch('/api/announcements')
      .then(r => r.json())
      .then(data => {
        announcements = data;
        if (data.length > 0) {
          showNextAnnouncement();
          setInterval(showNextAnnouncement, 8000);
        } else {
          if (annText) annText.textContent = '📢 Welcome to CGD Help Desk! Ask me anything about the department.';
        }
      })
      .catch(() => {
        if (annText) annText.textContent = '📢 Welcome to CGD Help Desk! Ask me anything about the department.';
      });
  }

  function showNextAnnouncement() {
    if (!annText || announcements.length === 0) return;
    const a = announcements[annIndex % announcements.length];
    annText.textContent = `📢 ${a.title} — ${a.content.substring(0, 90)}${a.content.length > 90 ? '...' : ''}`;
    annIndex++;
  }

  // ── Event Binding ────────────────────────────────────────────
  function bindEvents() {
    // Send button
    if (sendBtn) sendBtn.addEventListener('click', handleSend);

    // Enter key (no shift)
    if (userInput) {
      userInput.addEventListener('keydown', e => {
        if (e.key === 'Enter' && !e.shiftKey) {
          e.preventDefault();
          handleSend();
        }
      });
      userInput.addEventListener('input', () => {
        if (charCount) charCount.textContent = `${userInput.value.length}/500`;
        autoResizeTextarea();
      });
    }

    // Theme toggle
    if (themeToggle) themeToggle.addEventListener('click', () => applyTheme(theme === 'dark' ? 'light' : 'dark'));

    // Clear chat
    if (clearChatBtn) clearChatBtn.addEventListener('click', clearChat);

    // Announcement close
    const closeAnn = document.getElementById('closeAnn');
    if (closeAnn) closeAnn.addEventListener('click', () => { if (annBanner) annBanner.style.display = 'none'; });

    // Sidebar toggle (mobile)
    if (openSidebarBtn && chatSidebar) openSidebarBtn.addEventListener('click', () => chatSidebar.classList.add('open'));
    if (closeSidebarBtn && chatSidebar) closeSidebarBtn.addEventListener('click', () => chatSidebar.classList.remove('open'));

    // Sidebar nav links
    document.querySelectorAll('.sidebar-link[data-query]').forEach(link => {
      link.addEventListener('click', e => {
        e.preventDefault();
        document.querySelectorAll('.sidebar-link').forEach(l => l.classList.remove('active'));
        link.classList.add('active');
        if (chatSidebar) chatSidebar.classList.remove('open');
        const q = link.getAttribute('data-query');
        if (q) sendMessage(q);
      });
    });

    // Quick buttons
    document.querySelectorAll('.quick-btn[data-msg]').forEach(btn => {
      btn.addEventListener('click', () => {
        const msg = btn.getAttribute('data-msg');
        if (msg) sendMessage(msg);
      });
    });
  }

  function autoResizeTextarea() {
    if (!userInput) return;
    userInput.style.height = 'auto';
    userInput.style.height = Math.min(userInput.scrollHeight, 120) + 'px';
  }

  // ── Clear Chat ───────────────────────────────────────────────
  function clearChat() {
    if (!messagesContainer) return;
    const welcome = document.getElementById('welcomeMsg');
    messagesContainer.innerHTML = '';
    if (welcome) messagesContainer.appendChild(welcome);
  }

  // ── Send Handler ─────────────────────────────────────────────
  function handleSend() {
    if (!userInput) return;
    const text = userInput.value.trim();
    if (!text || isWaiting) return;
    sendMessage(text);
    userInput.value = '';
    userInput.style.height = 'auto';
    if (charCount) charCount.textContent = '0/500';
  }

  // ── Core: send message & get response ───────────────────────
  function sendMessage(text) {
    if (!text || isWaiting) return;

    appendUserMessage(text);
    setWaiting(true);
    showTypingIndicator();

    fetch('/api/chat', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ message: text })
    })
    .then(r => {
      if (!r.ok) throw new Error('Network error');
      return r.json();
    })
    .then(data => {
      removeTypingIndicator();
      appendBotMessage(data.response, data.timestamp, data.intent, data.confidence);
      setWaiting(false);
    })
    .catch(err => {
      console.error('Chat error:', err);
      removeTypingIndicator();
      appendBotMessage(
        '⚠️ Oops! I\'m having trouble connecting right now. Please check if the server is running and try again.',
        getCurrentTime(), 'error', 0
      );
      setWaiting(false);
    });
  }

  // ── Append user message ──────────────────────────────────────
  function appendUserMessage(text) {
    const row = document.createElement('div');
    row.className = 'msg-row user';
    row.innerHTML = `
      <div class="msg-content">
        <div class="msg-bubble user-bubble">
          <div class="msg-text">${escapeHtml(text)}</div>
          <div class="msg-time">${getCurrentTime()}</div>
        </div>
      </div>
      <div class="msg-avatar" style="background:linear-gradient(135deg,#475569,#334155)">
        <i class="fas fa-user" style="font-size:0.85rem"></i>
      </div>
    `;
    messagesContainer.appendChild(row);
    scrollToBottom();
  }

  // ── Append bot message ───────────────────────────────────────
  function appendBotMessage(text, time, intent, confidence) {
    const row = document.createElement('div');
    row.className = 'msg-row bot';

    const formattedText = formatBotText(text);

    let confidenceBadge = '';
    if (confidence && confidence > 0 && intent && intent !== 'fallback' && intent !== 'error' && intent !== 'unknown') {
      const confColor = confidence >= 70 ? '#10b981' : confidence >= 40 ? '#f59e0b' : '#94a3b8';
      confidenceBadge = `<div style="margin-top:0.4rem;font-size:0.67rem;color:${confColor};opacity:0.8;">
        🤖 Intent: ${intent} (${confidence}%)
      </div>`;
    }

    row.innerHTML = `
      <div class="msg-avatar"><i class="fas fa-robot" style="font-size:0.9rem"></i></div>
      <div class="msg-content">
        <div class="msg-bubble bot-bubble">
          <div class="msg-text">${formattedText}</div>
          ${confidenceBadge}
          <div class="msg-time">${time || getCurrentTime()}</div>
        </div>
      </div>
    `;
    messagesContainer.appendChild(row);
    scrollToBottom();
  }

  // ── Typing indicator ─────────────────────────────────────────
  function showTypingIndicator() {
    const row = document.createElement('div');
    row.className = 'msg-row bot';
    row.id = 'typingRow';
    row.innerHTML = `
      <div class="msg-avatar"><i class="fas fa-robot" style="font-size:0.9rem"></i></div>
      <div class="msg-content">
        <div class="msg-bubble bot-bubble">
          <div class="typing-indicator"><span></span><span></span><span></span></div>
        </div>
      </div>
    `;
    messagesContainer.appendChild(row);
    scrollToBottom();
    if (headerStatus) headerStatus.textContent = 'Thinking...';
  }

  function removeTypingIndicator() {
    const t = document.getElementById('typingRow');
    if (t) t.remove();
    if (headerStatus) headerStatus.textContent = 'Online • Powered by NLP';
  }

  // ── Helpers ──────────────────────────────────────────────────
  function setWaiting(val) {
    isWaiting = val;
    if (sendBtn) sendBtn.disabled = val;
    if (userInput) userInput.disabled = val;
  }

  function scrollToBottom() {
    if (messagesContainer) {
      setTimeout(() => {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
      }, 50);
    }
  }

  function getCurrentTime() {
    return new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.appendChild(document.createTextNode(text));
    return div.innerHTML;
  }

  /**
   * Format bot response text:
   * - **bold** → <strong>
   * - ## headings
   * - Markdown-style tables → HTML tables
   * - Newlines → <br>
   * - Emojis kept as-is
   */
  function formatBotText(text) {
    if (!text) return '';

    let html = escapeHtml(text);

    // Tables: | col | col |
    html = html.replace(/(\|.+\|\n?)+/g, (match) => {
      const rows = match.trim().split('\n');
      const isHeader = rows.length > 1 && /^[\s\|:-]+$/.test(rows[1]);
      let tableHtml = '<table style="width:100%;border-collapse:collapse;font-size:0.82rem;margin:0.5rem 0;">';
      rows.forEach((row, i) => {
        if (isHeader && i === 1) return;
        const cells = row.split('|').filter(c => c.trim() !== '');
        const tag = (i === 0 && isHeader) ? 'th' : 'td';
        const style = tag === 'th'
          ? 'background:rgba(99,102,241,0.15);padding:0.35rem 0.6rem;font-weight:700;text-align:left;border:1px solid rgba(99,102,241,0.2);'
          : 'padding:0.3rem 0.6rem;border:1px solid rgba(99,102,241,0.12);';
        tableHtml += `<tr>${cells.map(c => `<${tag} style="${style}">${c.trim()}</${tag}>`).join('')}</tr>`;
      });
      tableHtml += '</table>';
      return tableHtml;
    });

    // Bold **text**
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong style="color:var(--accent)">$1</strong>');

    // Italic *text*
    html = html.replace(/\*([^*]+)\*/g, '<em>$1</em>');

    // Headings ## text
    html = html.replace(/^## (.+)$/gm, '<div style="font-family:var(--font-display);font-size:1rem;font-weight:700;color:var(--primary);margin:0.5rem 0 0.25rem;">$1</div>');

    // Newlines
    html = html.replace(/\n/g, '<br>');

    return html;
  }

  // ── Start ────────────────────────────────────────────────────
  init();

})();
