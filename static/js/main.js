/* ═══════════════════════════════════════════════════════════════
   MAQSAD ACADEMY — Main JavaScript
═══════════════════════════════════════════════════════════════ */

const csrf = () => {
  const m = document.cookie.match(/csrftoken=([^;]+)/);
  return m ? m[1] : '';
};

// ── Init ───────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  initSidebar();
  initProgressBars();
  initCounters();
  initDiagnostic();
  initChat();
  initPasswordToggles();
  initPasswordStrength();
  initQuizTimer();
  initHeaderSearch();
  setActiveNav();
  initToasts();
});

// ── Sidebar ────────────────────────────────────────────────────
function initSidebar() {
  const toggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('appSidebar');
  const overlay = document.getElementById('sidebarOverlay');
  if (!toggle || !sidebar) return;
  toggle.addEventListener('click', () => {
    sidebar.classList.toggle('open');
    overlay?.classList.toggle('open');
  });
  overlay?.addEventListener('click', () => {
    sidebar.classList.remove('open');
    overlay.classList.remove('open');
  });
}

// ── Active nav ─────────────────────────────────────────────────
// Uses longest-prefix matching so only ONE link is active at a time.
// e.g. /diagnostic/results/1/ matches /diagnostic/results/ (len 21)
// over /diagnostic/ (len 13), so only "Natijalar" gets active.
function setActiveNav() {
  const path = location.pathname;

  const activateBest = (selector) => {
    const links = document.querySelectorAll(selector);
    // Remove server-rendered active classes first
    links.forEach(a => a.classList.remove('active'));

    let best = null, bestLen = 0;
    links.forEach(a => {
      const href = a.getAttribute('href');
      if (!href) return;
      if (href === '/' && path === '/') {
        if (1 > bestLen) { best = a; bestLen = 1; }
      } else if (href !== '/' && path.startsWith(href) && href.length > bestLen) {
        best = a;
        bestLen = href.length;
      }
    });
    if (best) best.classList.add('active');
  };

  activateBest('.sidebar-link');
  activateBest('.mob-nav-item');
}

// ── Progress Bars ──────────────────────────────────────────────
function initProgressBars() {
  document.querySelectorAll('.progress-bar[data-width]').forEach(bar => {
    bar.style.width = '0%';
    setTimeout(() => { bar.style.width = (parseFloat(bar.dataset.width) || 0) + '%'; }, 400);
  });
}

// ── Counters ───────────────────────────────────────────────────
function initCounters() {
  document.querySelectorAll('[data-counter]').forEach(el => {
    const target = parseInt(el.dataset.counter);
    const suffix = el.dataset.suffix || '';
    let cur = 0;
    const step = Math.max(1, Math.ceil(target / 60));
    const t = setInterval(() => {
      cur = Math.min(cur + step, target);
      el.textContent = cur.toLocaleString() + suffix;
      if (cur >= target) clearInterval(t);
    }, 25);
  });
}

// ── Toasts ─────────────────────────────────────────────────────
function initToasts() {
  document.querySelectorAll('.toast').forEach(el => {
    new bootstrap.Toast(el, { delay: 4500 }).show();
  });
}

// ══════════════════════════════════════════════════════════════
//  PASSWORD TOGGLE (show / hide)
// ══════════════════════════════════════════════════════════════
function initPasswordToggles() {
  document.querySelectorAll('[data-pw-toggle]').forEach(btn => {
    btn.addEventListener('click', () => {
      const targetId = btn.dataset.pwToggle;
      const input = document.getElementById(targetId);
      if (!input) return;
      const isText = input.type === 'text';
      input.type = isText ? 'password' : 'text';
      btn.querySelector('i').className = isText ? 'fas fa-eye' : 'fas fa-eye-slash';
    });
  });
}

// ══════════════════════════════════════════════════════════════
//  PASSWORD STRENGTH METER
// ══════════════════════════════════════════════════════════════
function initPasswordStrength() {
  const input = document.getElementById('id_password');
  const wrap  = document.getElementById('strengthWrap');
  if (!input || !wrap) return;

  input.addEventListener('input', () => {
    const pw = input.value;
    const score = getStrengthScore(pw);
    const bars  = wrap.querySelectorAll('.strength-bar');
    const label = wrap.querySelector('.strength-label');
    const levels = ['', 'Zaif', "O'rta", 'Yaxshi', 'Kuchli'];
    const colors = ['', 'active-weak', 'active-fair', 'active-good', 'active-strong'];
    const textColors = ['', '#EF4444', '#F59E0B', '#3B82F6', '#10B981'];

    bars.forEach((b, i) => {
      b.className = 'strength-bar' + (i < score ? ' ' + colors[score] : '');
    });
    if (label) {
      label.textContent = pw.length ? levels[score] : '';
      label.style.color = textColors[score] || '';
    }
  });
}

function getStrengthScore(pw) {
  let s = 0;
  if (pw.length >= 8)          s++;
  if (pw.length >= 12)         s++;
  if (/[A-Z]/.test(pw))        s++;
  if (/[0-9]/.test(pw))        s++;
  if (/[^A-Za-z0-9]/.test(pw)) s++;
  return Math.min(4, Math.max(1, Math.ceil(s * 4 / 5)));
}

// ══════════════════════════════════════════════════════════════
//  DIAGNOSTIC TEST
// ══════════════════════════════════════════════════════════════
let currentQ = 0, totalQ = 0, answers = {};

function initDiagnostic() {
  const slides = document.querySelectorAll('.question-slide');
  if (!slides.length) return;
  totalQ = slides.length;
  showQ(0);
}

function showQ(idx) {
  document.querySelectorAll('.question-slide').forEach((el, i) => el.classList.toggle('d-none', i !== idx));
  currentQ = idx;
  const fill    = document.getElementById('diagFill');
  const counter = document.getElementById('diagCounter');
  if (fill)    fill.style.width = ((idx + 1) / totalQ * 100) + '%';
  if (counter) counter.textContent = `${idx + 1} / ${totalQ}`;
  const prevBtn   = document.getElementById('prevBtn');
  const nextBtn   = document.getElementById('nextBtn');
  const submitBtn = document.getElementById('submitBtn');
  if (prevBtn) prevBtn.disabled = idx === 0;
  if (nextBtn && submitBtn) {
    const last = idx === totalQ - 1;
    nextBtn.classList.toggle('d-none', last);
    submitBtn.classList.toggle('d-none', !last);
  }
}
window.nextQ = () => { if (currentQ < totalQ - 1) showQ(currentQ + 1); };
window.prevQ = () => { if (currentQ > 0) showQ(currentQ - 1); };

window.selectAnswer = (qId, choiceId, el) => {
  answers[qId] = choiceId;
  el.closest('.choices-container').querySelectorAll('.choice-item').forEach(c => c.classList.remove('selected'));
  el.classList.add('selected');
};

window.submitDiagnostic = async () => {
  const unanswered = document.querySelectorAll('.question-slide').length - Object.keys(answers).length;
  if (unanswered > 0 && !confirm(`${unanswered} ta savol javobsiz. Davom etasizmi?`)) return;
  const btn = document.getElementById('submitBtn');
  if (btn) { btn.disabled = true; btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Yuborilmoqda...'; }
  try {
    const res = await fetch('/diagnostic/submit/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf() },
      body: JSON.stringify({ answers }),
    });
    const data = await res.json();
    if (data.success) location.href = data.redirect;
  } catch { alert("Xato yuz berdi. Qayta urinib ko'ring."); if (btn) btn.disabled = false; }
};

// ══════════════════════════════════════════════════════════════
//  QUIZ
// ══════════════════════════════════════════════════════════════
window.selectQuiz = (qId, choiceId, el) => {
  el.closest('.quiz-choices').querySelectorAll('.quiz-choice').forEach(c => c.classList.remove('selected'));
  el.classList.add('selected');
  const hidden = document.getElementById(`q_${qId}`);
  if (hidden) hidden.value = choiceId;
};

// ── Quiz Timer ─────────────────────────────────────────────────
function initQuizTimer() {
  const timerEl = document.getElementById('quizTimer');
  if (!timerEl) return;
  let remaining = parseInt(timerEl.dataset.seconds || 0);
  if (!remaining) return;

  const display = document.getElementById('timerDisplay');
  const form    = document.getElementById('quizForm');

  const tick = () => {
    const m = Math.floor(remaining / 60);
    const s = remaining % 60;
    if (display) display.textContent = `${m}:${String(s).padStart(2, '0')}`;

    if (remaining <= 30)  timerEl.classList.add('danger');
    else if (remaining <= 60) timerEl.classList.add('warning');

    if (remaining <= 0) { form?.submit(); return; }
    remaining--;
    setTimeout(tick, 1000);
  };
  tick();
}

// ══════════════════════════════════════════════════════════════
//  AI MENTOR CHAT
// ══════════════════════════════════════════════════════════════
function initChat() {
  const wrap = document.getElementById('chatMessages');
  if (wrap) wrap.scrollTop = wrap.scrollHeight;
  // Submit va keydown mentor/chat.html template ichida boshqariladi
}

async function sendChat(e) {
  e.preventDefault();
  const inp = document.getElementById('chatInput');
  const msg = inp?.value.trim();
  if (!msg) return;
  appendBubble('user', msg);
  inp.value = '';
  const typing = appendTyping();
  document.getElementById('chatSend') && (document.getElementById('chatSend').disabled = true);
  try {
    const fd = new FormData();
    fd.append('message', msg);
    fd.append('csrfmiddlewaretoken', csrf());
    const res = await fetch('/mentor/', {
      method: 'POST',
      headers: { 'X-Requested-With': 'XMLHttpRequest' },
      body: fd,
    });
    const data = await res.json();
    typing?.remove();
    appendBubble('mentor', data.response);
  } catch {
    typing?.remove();
    appendBubble('mentor', "Kechirasiz, xato yuz berdi.");
  }
  document.getElementById('chatSend') && (document.getElementById('chatSend').disabled = false);
}

function appendBubble(role, text) {
  const wrap = document.getElementById('chatMessages');
  if (!wrap) return;
  const div = document.createElement('div');
  div.className = `msg-wrap ${role === 'user' ? 'user' : ''}`;

  if (role === 'mentor') {
    const avatar = document.createElement('div');
    avatar.className = 'msg-avatar-sm';
    avatar.textContent = 'AI';

    const bubble = document.createElement('div');
    bubble.className = 'msg-bubble mentor';
    bubble.textContent = text;

    div.appendChild(avatar);
    div.appendChild(bubble);
  } else {
    const bubble = document.createElement('div');
    bubble.className = 'msg-bubble user';
    bubble.textContent = text;
    div.appendChild(bubble);
  }

  wrap.appendChild(div);
  wrap.scrollTop = wrap.scrollHeight;
  return div;
}

function appendTyping() {
  const wrap = document.getElementById('chatMessages');
  if (!wrap) return null;
  const div = document.createElement('div');
  div.className = 'msg-wrap';

  const avatar = document.createElement('div');
  avatar.className = 'msg-avatar-sm';
  avatar.textContent = 'AI';

  const bubble = document.createElement('div');
  bubble.className = 'msg-bubble mentor';

  const typing = document.createElement('div');
  typing.className = 'typing-indicator';
  typing.innerHTML = '<span></span><span></span><span></span>';

  bubble.appendChild(typing);
  div.appendChild(avatar);
  div.appendChild(bubble);

  wrap.appendChild(div);
  wrap.scrollTop = wrap.scrollHeight;
  return div;
}

window.sendQuick = text => {
  const inp = document.getElementById('chatInput');
  if (inp) { inp.value = text; document.getElementById('chatForm')?.dispatchEvent(new Event('submit', { bubbles: true })); }
};

// ══════════════════════════════════════════════════════════════
//  HEADER SEARCH
// ══════════════════════════════════════════════════════════════
function initHeaderSearch() {
  const form = document.getElementById('headerSearchForm');
  if (!form) return;
  form.addEventListener('submit', e => {
    e.preventDefault();
    const q = form.querySelector('input').value.trim();
    if (q) window.location.href = `/search/?q=${encodeURIComponent(q)}`;
  });
}

// ══════════════════════════════════════════════════════════════
//  COURSE COMPLETION CONFETTI
// ══════════════════════════════════════════════════════════════
function launchConfetti() {
  const colors = ['#4F46E5','#10B981','#F59E0B','#EF4444','#6366F1','#818CF8'];
  const container = document.createElement('div');
  container.className = 'confetti-container';
  document.body.appendChild(container);

  for (let i = 0; i < 80; i++) {
    const piece = document.createElement('div');
    piece.className = 'confetti-piece';
    piece.style.cssText = `
      left: ${Math.random() * 100}%;
      background: ${colors[Math.floor(Math.random() * colors.length)]};
      border-radius: ${Math.random() > .5 ? '50%' : '2px'};
      width: ${6 + Math.random() * 8}px;
      height: ${6 + Math.random() * 8}px;
      animation-duration: ${1.5 + Math.random() * 2}s;
      animation-delay: ${Math.random() * .8}s;
    `;
    container.appendChild(piece);
  }
  setTimeout(() => container.remove(), 4000);
}

// Auto-launch confetti if completion modal is shown
document.addEventListener('DOMContentLoaded', () => {
  if (document.getElementById('completionModal')) {
    const modal = new bootstrap.Modal(document.getElementById('completionModal'));
    modal.show();
    setTimeout(launchConfetti, 300);
  }
});
