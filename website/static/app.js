(() => {
  'use strict';

  const app = document.getElementById('app');
  const state = {
    authenticated: false,
    catalog: null,
    noteCache: new Map(),
    revealedSolutions: new Map(),
    retrying: new Set(),
    exam: null,
    activeQuestion: null,
    activeView: '',
    busy: false,
    routeSeq: 0,
  };

  const iconPaths = {
    book: '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2Z"/>',
    test: '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 3.5h6M8 9h8M8 13h8M8 17h5"/>',
    wrong: '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 9 6 6m0-6-6 6"/>',
    history: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    logout: '<path d="M10 17l5-5-5-5M15 12H3"/><path d="M12 3h6a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-6"/>',
    menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
    arrow: '<path d="M5 12h14m-6-6 6 6-6 6"/>',
    back: '<path d="M19 12H5m6 6-6-6 6-6"/>',
    check: '<path d="m5 12 4 4L19 6"/>',
    close: '<path d="M6 6l12 12M18 6 6 18"/>',
    trash: '<path d="M3 6h18M8 6V4h8v2m3 0-1 15H6L5 6m5 4v7m4-7v7"/>',
    play: '<path d="m8 5 11 7-11 7V5Z"/>',
  };

  function icon(name, className = '') {
    return `<svg class="${className}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${iconPaths[name] || ''}</svg>`;
  }

  function esc(value) {
    return String(value == null ? '' : value).replace(/[&<>"']/g, char => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
    })[char]);
  }

  function plain(html) {
    const holder = document.createElement('div');
    holder.innerHTML = html || '';
    return (holder.textContent || '').replace(/\s+/g, ' ').trim();
  }

  function short(html, length = 180) {
    const text = plain(html);
    return text.length > length ? `${text.slice(0, length).trimEnd()}…` : text;
  }

  function noteHash(doc, item = '') {
    return `#notes?doc=${encodeURIComponent(doc)}${item ? `&item=${encodeURIComponent(item)}` : ''}`;
  }

  const practiceViews = ['tests', 'mock-2022-2025', 'mock-2026', 'pz-exams'];
  const practiceTitles = {
    tests: 'Practice tests',
    'mock-2022-2025': '2022-2025 mock',
    'mock-2026': '2026 mock',
    'pz-exams': 'PZ exams',
  };

  function practiceHash(view, bank, section, question) {
    const parts = [`bank=${encodeURIComponent(bank)}`];
    if (section) parts.push(`section=${encodeURIComponent(section)}`);
    if (question) parts.push(`q=${encodeURIComponent(question)}`);
    return `#${view}?${parts.join('&')}`;
  }

  function routeParts() {
    const raw = location.hash.replace(/^#/, '');
    const cut = raw.indexOf('?');
    return {
      name: (cut < 0 ? raw : raw.slice(0, cut)) || 'notes',
      params: new URLSearchParams(cut < 0 ? '' : raw.slice(cut + 1)),
    };
  }

  async function api(path, options = {}) {
    const { allowUnauthorized = false, ...fetchOptions } = options;
    const response = await fetch(path, {
      credentials: 'same-origin',
      headers: { Accept: 'application/json', ...(fetchOptions.body ? { 'Content-Type': 'application/json' } : {}), ...fetchOptions.headers },
      ...fetchOptions,
    });
    const body = await response.json().catch(() => ({}));
    if (!response.ok) {
      if (response.status === 401 && !allowUnauthorized) {
        state.authenticated = false;
        renderLogin('Your session ended. Enter the password to continue.');
      }
      const error = new Error(body.error || body.message || `Request failed (${response.status})`);
      error.status = response.status;
      throw error;
    }
    return body;
  }

  function showToast(message, error = false) {
    document.querySelector('.toast')?.remove();
    const box = document.createElement('div');
    box.className = `toast${error ? ' error' : ''}`;
    box.textContent = message;
    document.body.append(box);
    setTimeout(() => box.remove(), 3200);
  }

  function renderLogin(error = '') {
    document.title = 'Sign in · CFA Study System';
    app.innerHTML = `
      <div class="login-layout">
        <div class="login-intro">
          <div class="brand"><span class="brand-mark">C</span><span>CFA Study System</span></div>
          <div><p class="eyebrow">Your private study desk</p><h1>Study with<br>clarity.</h1></div>
          <p>Read the notes, work through the question banks, and return to the questions that need another look.</p>
        </div>
        <div class="login-form-wrap">
          <div class="login-card">
            <p class="eyebrow">Welcome back</p>
            <h2>Sign in to study</h2>
            <p class="subline">Enter the site password to open your notes and saved practice history.</p>
            <form id="login-form">
              <label class="field-label" for="password">Password</label>
              <input id="password" class="field-input" type="password" name="password" autocomplete="current-password" placeholder="Enter password" required autofocus>
              <button class="primary-button" type="submit">Open study desk ${icon('arrow', 'button-icon')}</button>
              <p class="form-error" role="alert">${esc(error)}</p>
            </form>
            <p class="login-note">Your answers are saved on this device's study server.</p>
          </div>
        </div>
      </div>`;
    document.getElementById('password')?.focus();
  }

  function navLink(view, label, iconName, active, count = '') {
    return `<a class="nav-link${active ? ' active' : ''}" href="#${view}" ${active ? 'aria-current="page"' : ''}>${icon(iconName)}<span>${label}</span>${count !== '' ? `<span class="nav-count">${esc(count)}</span>` : ''}</a>`;
  }

  function renderShell(view) {
    const active = view === 'wrong-exam' ? 'wrong' : view;
    const title = { notes: 'Read notes', ...practiceTitles, wrong: 'Wrong questions', 'wrong-exam': 'Wrong-question exam', history: 'Answer history' }[view] || 'Study desk';
    const stats = state.catalog?.stats || {};
    const attempts = Number(stats.attempts || 0);
    const wrong = Number(stats.wrong || 0);
    document.title = `${title} · CFA Study System`;
    app.innerHTML = `
      <div class="app-shell" id="app-shell">
        <div class="mobile-overlay" data-action="close-nav"></div>
        <aside class="app-sidebar" aria-label="Main navigation">
          <a href="#notes" class="brand"><span class="brand-mark">C</span><span>CFA Study System</span></a>
          <div><div class="sidebar-label">Workspace</div><nav class="main-nav" aria-label="Study areas">
            ${navLink('notes', 'Notes', 'book', active === 'notes')}
            ${navLink('tests', 'Tests', 'test', active === 'tests')}
            ${navLink('mock-2022-2025', '2022-2025 mock', 'test', active === 'mock-2022-2025')}
            ${navLink('mock-2026', '2026 mock', 'test', active === 'mock-2026')}
            ${navLink('pz-exams', 'PZ exams', 'test', active === 'pz-exams')}
            ${navLink('wrong', 'Wrong questions', 'wrong', active === 'wrong', wrong)}
            ${navLink('history', 'Answer history', 'history', active === 'history')}
          </nav></div>
          <div class="sidebar-bottom">
            <div class="sidebar-progress"><div class="sidebar-label" style="padding:0;margin:0 0 10px">Your progress</div>
              <div class="sidebar-progress-row"><div><strong id="sidebar-attempts">${esc(attempts)}</strong><span>answers saved</span></div><div><strong id="sidebar-wrong">${esc(wrong)}</strong><span>to revisit</span></div></div>
            </div>
            <button class="logout-link" type="button" data-action="logout">${icon('logout')} Sign out</button>
          </div>
        </aside>
        <div class="workspace">
          <header class="topbar"><div class="topbar-left"><button class="menu-button" type="button" data-action="toggle-nav" aria-label="Open navigation">${icon('menu')}</button>
            <div><span class="topbar-kicker">CFA STUDY SYSTEM</span><span class="topbar-title">${esc(title)}</span></div></div>
            <div class="topbar-right"><span class="topbar-dot"></span> Study workspace</div>
          </header>
          <main class="main-content" id="main-content"><div class="loading-screen" style="min-height:55vh"><span class="spinner" aria-hidden="true"></span><span>Loading content…</span></div></main>
        </div>
      </div>`;
  }

  function setMain(html, seq) {
    if (seq != null && seq !== state.routeSeq) return;
    const target = document.getElementById('main-content');
    if (target) target.innerHTML = html;
    window.scrollTo({ top: 0, behavior: 'instant' });
    const outline = target?.querySelector('.outline-card');
    const current = outline?.querySelector('.outline-link.active');
    if (outline && current) {
      const bounds = outline.getBoundingClientRect();
      const active = current.getBoundingClientRect();
      if (active.top < bounds.top + 45 || active.bottom > bounds.bottom - 35) {
        outline.scrollTop += active.top - bounds.top - outline.clientHeight / 2;
      }
    }
  }

  function scrollToNoteTarget(params, smooth = false) {
    const reader = document.querySelector('.reader-body[data-note-id]');
    if (!reader) return;
    const contents = document.querySelector('.notes-outline');
    contents?.classList.remove('is-open');
    contents?.querySelector('[data-action="toggle-note-contents"]')?.setAttribute('aria-expanded', 'false');
    const item = params.get('item');
    const page = params.get('page');
    const anchor = item && document.getElementById(item)?.closest('.reader-body') === reader
      ? item : page ? `source-page-${page}` : '';
    const target = anchor ? document.getElementById(anchor) : null;
    if (target && reader.contains(target)) {
      target.scrollIntoView({ block: 'start', behavior: smooth ? 'smooth' : 'instant' });
    } else if (!item && !page) {
      window.scrollTo({ top: 0, behavior: smooth ? 'smooth' : 'instant' });
    }
    requestAnimationFrame(updateActiveNoteTopic);
  }

  function updateActiveNoteTopic() {
    if (state.activeView !== 'notes') return;
    const reader = document.querySelector('.reader-body[data-note-id]');
    const links = [...document.querySelectorAll('.note-topic-link[data-topic-anchor]')];
    if (!reader || !links.length) return;
    const threshold = window.matchMedia('(max-width: 660px)').matches ? 150 : 125;
    let activeIndex = 0;
    for (let index = 0; index < links.length; index += 1) {
      const target = document.getElementById(links[index].dataset.topicAnchor);
      if (!target || !reader.contains(target)) continue;
      if (target.getBoundingClientRect().top > threshold) break;
      activeIndex = index;
    }
    links.forEach((link, index) => {
      const active = index === activeIndex;
      link.classList.toggle('active', active);
      if (active) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }

  function errorMain(error) {
    setMain(`<div class="empty-state"><div class="empty-illustration">!</div><h2>Content could not be loaded</h2><p>${esc(error.message || error)}</p><button class="secondary-button" type="button" data-action="retry-route">Try again</button></div>`);
  }

  function pageHeader(eyebrow, title, subtitle, actions = '') {
    return `<div class="page-header"><div><p class="eyebrow">${esc(eyebrow)}</p><h1>${esc(title)}</h1>${subtitle ? `<p class="page-subtitle">${esc(subtitle)}</p>` : ''}</div>${actions ? `<div class="header-actions">${actions}</div>` : ''}</div>`;
  }

  async function renderNotes(params, seq) {
    const summaries = state.catalog?.notes || [];
    const docId = params.get('doc') || summaries[0]?.id;
    if (!docId) return setMain('<div class="empty-state"><h2>No notes found</h2><p>Build the notes content to start reading.</p></div>', seq);
    let doc = state.noteCache.get(docId);
    if (!doc) {
      doc = await api(`/api/notes/${encodeURIComponent(docId)}`);
      state.noteCache.set(docId, doc);
    }
    if (seq !== state.routeSeq) return;
    const sections = doc.sections || [];
    const entries = sections.flatMap(section => (section.pages || []).map(page => ({ page, section })));
    if (!entries.length) return setMain('<div class="empty-state"><h2>This note is empty</h2></div>', seq);
    const noteSelect = `<select class="select-input" aria-label="Choose note" data-select="note">${summaries.map(item => `<option value="${esc(item.id)}" ${item.id === docId ? 'selected' : ''}>${esc(item.title)}</option>`).join('')}</select>`;
    const pageNumbers = new Set(entries.map(entry => String(entry.page.number)));
    const noteTopics = Array.isArray(doc.outline)
      ? doc.outline.filter(item => item && item.title && pageNumbers.has(String(item.page)))
      : [];
    const requestedItem = params.get('item');
    const activeTopic = requestedItem ? noteTopics.findIndex(item => item.anchor === requestedItem) : 0;
    const outline = noteTopics.length
      ? `<nav class="note-topic-list" aria-label="Top-level note topics">${noteTopics.map((item, position) => {
        const active = position === activeTopic;
        return `<a class="outline-link note-topic-link${active ? ' active' : ''}" data-topic-anchor="${esc(item.anchor)}" href="${noteHash(docId, item.anchor)}" ${active ? 'aria-current="location"' : ''}>${esc(item.title)}</a>`;
      }).join('')}</nav>`
      : `<nav class="note-topic-list" aria-label="Note sections">${sections.map(section => {
        const first = section.pages?.[0];
        return first ? `<a class="outline-link note-topic-link" href="${noteHash(docId, `source-page-${first.number}`)}">${esc(section.title)}</a>` : '';
      }).join('')}</nav>`;
    const fullHtml = doc.full_html || entries.map(entry =>
      `<div id="source-page-${esc(entry.page.number)}">${entry.page.html || ''}</div>`).join('\n');
    const header = pageHeader('Notes / Reading', doc.title, `${noteTopics.length ? `${noteTopics.length} topics` : `${sections.length} sections`} · Continuous note`);
    setMain(`${header}<div class="study-layout notes-layout">
      <aside class="outline-card notes-outline" aria-label="Notes contents"><button class="mobile-note-contents" type="button" data-action="toggle-note-contents" aria-controls="note-outline-list" aria-expanded="false">${icon('menu')} Contents <span>${esc(noteTopics.length || sections.length)}</span></button><div class="outline-top"><p class="outline-heading">Choose a note</p>${noteSelect}</div><div class="outline-list" id="note-outline-list">${outline}</div></aside>
      <article class="reader-card continuous-reader" aria-label="Complete note">
        <div class="reader-body rich-content" data-note-id="${esc(docId)}">${fullHtml}</div>
      </article>
    </div>`, seq);
    requestAnimationFrame(() => {
      if (seq !== state.routeSeq) return;
      scrollToNoteTarget(params);
    });
  }

  function questionOutline(view, bank, section, questions, activeId) {
    const bankSelect = `<select class="select-input" aria-label="Choose question bank" title="${esc(bank.title)}" data-select="bank">${(state.catalog?.banks || []).filter(item => (item.collection || 'tests') === view).map(item => `<option value="${esc(item.id)}" ${item.id === bank.id ? 'selected' : ''}>${esc(item.title)}</option>`).join('')}</select>`;
    const sections = (bank.sections || []).map(item => {
      const isActive = item.id === section?.id;
      const questionLinks = isActive ? questions.map((question, i) => `<a class="outline-link${question.id === activeId ? ' active' : ''}" href="${practiceHash(view, bank.id, item.id, question.id)}" ${question.id === activeId ? 'aria-current="page"' : ''}><span class="outline-number">${i + 1}</span><span>${esc(String(question.number || i + 1).startsWith('Part ') ? question.number : `Question ${question.number || i + 1}`)}</span></a>`).join('') : '';
      return `<details class="outline-section" ${isActive ? 'open' : ''}><summary>${esc(item.title)} <span class="muted" style="margin-left:auto;font-size:10px">${esc(item.count ?? '')}</span></summary><div class="outline-items">${isActive ? questionLinks : `<a class="outline-link" href="${practiceHash(view, bank.id, item.id)}">Open section</a>`}</div></details>`;
    }).join('');
    return `<aside class="outline-card" aria-label="Test contents"><div class="outline-top"><p class="outline-heading">Question bank</p>${bankSelect}</div><div class="outline-list">${sections || '<div class="outline-empty">No sections found.</div>'}</div></aside>`;
  }

  function attemptFor(question, examResult = null) {
    if (examResult) return examResult.attempt || { choice: examResult.choice, correct: examResult.correct };
    if (state.retrying.has(question.id)) return null;
    return question.last_attempt || null;
  }

  function renderOptions(question, attempt, correctKey, locked, mode) {
    const choice = attempt?.choice ? String(attempt.choice).toUpperCase() : null;
    return `<div class="answer-intro">Choose an answer</div><div class="answer-list" role="group" aria-label="Answer choices">${(question.options || []).map(option => {
      const key = String(option.key || '').toUpperCase();
      const isCorrect = locked && correctKey && key === String(correctKey).toUpperCase();
      const isWrong = locked && choice === key && correctKey && !isCorrect;
      const isSelected = locked && choice === key && !correctKey;
      const cls = `${locked ? ' locked' : ''}${isCorrect ? ' is-correct' : ''}${isWrong ? ' is-wrong' : ''}${isSelected ? ' is-selected' : ''}`;
      const label = isCorrect ? 'Correct answer' : isWrong ? 'Your choice' : isSelected ? 'Your choice' : '';
      return `<label class="answer-option${cls}"><input type="radio" name="answer-${esc(question.id)}" value="${esc(key)}" data-question-id="${esc(question.id)}" data-mode="${esc(mode)}" ${locked ? 'disabled' : ''} aria-label="Choice ${esc(key)}"><span class="option-key">${esc(key)}</span><div class="option-body rich-content">${option.html || ''}</div>${label ? `<span class="option-result">${esc(label)}</span>` : ''}</label>`;
    }).join('')}</div>`;
  }

  function renderFeedback(question, attempt, correctKey, solution, mode) {
    if (!attempt && !solution) return '';
    const graded = question.grading_status === 'graded' && attempt && attempt.correct != null;
    const reviewed = attempt && attempt.correct != null;
    const result = reviewed ? Boolean(attempt.correct) : null;
    const className = result === true ? '' : result === false ? ' incorrect' : ' ungraded';
    const heading = graded ? (result ? 'Correct answer' : 'Review this one') : reviewed ? (result ? 'Marked correct' : 'Marked incorrect') : attempt ? 'Answer saved' : 'Source solution';
    const detail = graded ? `<p style="margin:7px 0 0;font-size:12px">${result ? 'You chose the correct option.' : `Your choice was ${esc(attempt.choice || '—')}.`} <strong>The correct answer is ${esc(correctKey || 'shown below')}.</strong></p>` : attempt ? `<p style="margin:7px 0 0;font-size:12px">Compare your ${question.options?.length ? 'choice' : 'response'} with the source answer below, then mark your result. Incorrect answers are added to Wrong questions.</p>` : '';
    const written = attempt?.response_text || attempt?.text;
    const response = written ? `<div class="response-preview"><strong>Your response</strong><br>${esc(written)}</div>` : '';
    const selfGrade = attempt && question.grading_status !== 'graded' && solution ? `<div class="button-row self-grade-actions"><button class="secondary-button${result === true ? ' selected' : ''}" type="button" data-action="self-grade" data-question-id="${esc(question.id)}" data-correct="true">I got it right</button><button class="danger-button${result === false ? ' selected' : ''}" type="button" data-action="self-grade" data-question-id="${esc(question.id)}" data-correct="false">I got it wrong</button></div>` : '';
    return `<div class="feedback-card${className}" role="status"><h3 class="feedback-title">${result === true ? icon('check', 'button-icon') : result === false ? icon('close', 'button-icon') : ''}${heading}</h3>${detail}${response}${solution ? `<div class="rich-content">${solution}</div>` : ''}${selfGrade}${attempt && mode === 'tests' ? `<button class="quiet-button" type="button" data-action="retry-question" data-question-id="${esc(question.id)}" style="margin-top:12px">Try this question again</button>` : ''}</div>`;
  }

  function renderQuestion(question, options = {}) {
    const mode = options.mode || 'tests';
    const examResult = options.examResult || null;
    const retrying = mode === 'tests' && state.retrying.has(question.id);
    const attempt = mode === 'exam' ? (examResult?.attempt || null) : attemptFor(question, examResult);
    const correctKey = mode === 'exam' ? (examResult?.correct_key ?? null) : retrying ? null : (question.correct_key ?? null);
    const solution = mode === 'exam' ? (examResult?.solution_html || '') : retrying ? '' : (question.solution_html || state.revealedSolutions.get(question.id) || '');
    const hasChoices = Array.isArray(question.options) && question.options.length > 0;
    const locked = Boolean(attempt);
    const vignette = question.context_html ? `<section class="vignette-card"><h3 class="vignette-title">${esc(question.group_title || 'Shared case / exhibit')}</h3><div class="rich-content">${question.context_html}</div></section>` : '';
    const choiceArea = hasChoices ? renderOptions(question, attempt, correctKey, locked, mode) : attempt ? '' : `<div class="answer-intro">Your response</div><form class="free-response-form" data-question-id="${esc(question.id)}" data-mode="${esc(mode)}"><textarea class="answer-textarea" name="text" aria-label="Write your answer" placeholder="Write your answer here…" required></textarea><div class="button-row" style="margin-top:11px"><button class="primary-button" type="submit">Save answer &amp; see solution</button></div></form>`;
    const reveal = mode === 'tests' && question.grading_status !== 'graded' && !attempt && !solution ? `<button class="quiet-button" type="button" data-action="reveal-solution" data-question-id="${esc(question.id)}">Reveal source solution</button>` : '';
    const feedback = renderFeedback(question, attempt, correctKey, solution, mode);
    const status = question.grading_status === 'graded' ? '<span class="pill accent">Auto graded</span>' : '<span class="pill">Source solution</span>';
    const number = question.number || '';
    return `${vignette}<article class="question-card"><div class="question-card-head"><div class="question-meta">${status}<span class="pill">${esc(question.section_title || '')}</span></div><h2 class="question-title">${esc(String(number).startsWith('Part ') ? number : `Question ${number}`)}</h2></div><div class="question-card-body"><div class="rich-content">${question.prompt_html || ''}</div>${choiceArea}${reveal ? `<div style="margin-top:10px">${reveal}</div>` : ''}${feedback}</div>${options.footer || ''}</article>`;
  }

  async function renderTests(params, seq, view = 'tests') {
    const banks = (state.catalog?.banks || []).filter(item => (item.collection || 'tests') === view);
    const bankId = params.get('bank') || banks[0]?.id;
    const bank = banks.find(item => item.id === bankId) || banks[0];
    if (!bank) return setMain('<div class="empty-state"><h2>No question banks found</h2><p>Build the question content to start practicing.</p></div>', seq);
    const sectionId = params.get('section') || bank.sections?.[0]?.id || '';
    const section = (bank.sections || []).find(item => item.id === sectionId) || bank.sections?.[0] || { id: '', title: 'Questions' };
    const query = new URLSearchParams({ bank_id: bank.id });
    if (section.id) query.set('section_id', section.id);
    const data = await api(`/api/questions?${query}`);
    if (seq !== state.routeSeq) return;
    const questions = data.questions || [];
    const requested = params.get('q');
    let index = questions.findIndex(item => item.id === requested);
    if (index < 0) index = 0;
    const question = questions[index];
    const header = pageHeader(practiceTitles[view] || 'Tests / Practice', bank.title, section.title, `<span class="pill accent">${questions.length} questions</span>`);
    if (!question) return setMain(`${header}<div class="study-layout">${questionOutline(view, bank, section, [], '')}<div class="empty-state"><h2>No questions in this section</h2><p>Choose another section from the left.</p></div></div>`, seq);
    state.activeQuestion = question;
    const previous = questions[index - 1];
    const next = questions[index + 1];
    const footer = `<div class="question-footer"><div class="question-progress"><span>${index + 1} of ${questions.length}</span><div class="progress-track"><div class="progress-fill" style="width:${((index + 1) / questions.length) * 100}%"></div></div></div><div class="button-row"><a class="secondary-button" href="${previous ? practiceHash(view, bank.id, section.id, previous.id) : '#'}" ${previous ? '' : 'aria-disabled="true" tabindex="-1" style="visibility:hidden"'}>${icon('back', 'button-icon')} Previous</a><a class="secondary-button" href="${next ? practiceHash(view, bank.id, section.id, next.id) : '#'}" ${next ? '' : 'aria-disabled="true" tabindex="-1" style="visibility:hidden"'}>Next ${icon('arrow', 'button-icon')}</a></div></div>`;
    setMain(`${header}<div class="study-layout">${questionOutline(view, bank, section, questions, question.id)}<div>${renderQuestion(question, { mode: 'tests', footer })}</div></div>`, seq);
  }

  function groupWrong(questions) {
    const groups = new Map();
    for (const question of questions) {
      const key = `${question.bank_id}|${question.section_id}`;
      if (!groups.has(key)) groups.set(key, { title: `${question.bank_title || 'Question bank'} · ${question.section_title || 'Section'}`, questions: [] });
      groups.get(key).questions.push(question);
    }
    return [...groups.values()];
  }

  async function renderWrong(seq) {
    const data = await api('/api/wrong');
    if (seq !== state.routeSeq) return;
    const questions = data.questions || [];
    const header = pageHeader('Review / Question set', 'Wrong questions', 'Questions stay here until you remove them.', `<span class="pill warning">${questions.length} to revisit</span>${questions.length ? `<button class="primary-button" type="button" data-action="start-exam">${icon('play', 'button-icon')} Exam all wrong questions</button>` : ''}`);
    if (!questions.length) return setMain(`${header}<div class="empty-state"><div class="empty-illustration">✓</div><h2>Your wrong-question set is empty</h2><p>Incorrect multiple-choice answers appear here automatically. You can also mark written responses incorrect after comparing them with the source answer.</p><a class="primary-button" href="#tests">Open the tests ${icon('arrow', 'button-icon')}</a></div>`, seq);
    const groups = groupWrong(questions).map(group => `<section><h2 class="list-group-heading">${esc(group.title)}</h2><div class="wrong-list">${group.questions.map(question => `<article class="wrong-card"><div><span class="pill">${esc(String(question.number || '').startsWith('Part ') ? question.number : `Question ${question.number || ''}`)}</span><h3>${esc(short(question.prompt_html, 110) || `Question ${question.number || ''}`)}</h3><p>${esc(question.group_title || 'Review your answer and the source solution.')}</p></div><div class="button-row"><a class="secondary-button" href="${practiceHash(question.collection || 'tests', question.bank_id, question.section_id, question.id)}">Review</a><button class="danger-button" type="button" data-action="remove-wrong" data-question-id="${esc(question.id)}">${icon('trash', 'button-icon')} Remove</button></div></article>`).join('')}</div></section>`).join('');
    setMain(`${header}${groups}`, seq);
  }

  async function renderExam(seq) {
    if (!state.exam) {
      const data = await api('/api/wrong?exam=1');
      state.exam = { questions: data.questions || [], index: 0, results: new Map() };
    }
    if (seq != null && seq !== state.routeSeq) return;
    const exam = state.exam;
    const total = exam.questions.length;
    const header = pageHeader('Review / Exam mode', 'Wrong-question exam', 'Work through every question currently in your wrong-question set.', `<span class="pill accent">${Math.min(exam.index + 1, total)} / ${total}</span>`);
    if (!total) return setMain(`${header}<div class="empty-state"><h2>No questions to test yet</h2><p>Incorrect multiple-choice answers and written responses you mark wrong will appear here.</p><a href="#tests" class="primary-button">Open the tests</a></div>`, seq);
    if (exam.index >= total) {
      const results = [...exam.results.values()];
      const correct = results.filter(item => item.correct === true).length;
      const incorrect = results.filter(item => item.correct === false).length;
      return setMain(`${header}<div class="panel-card exam-complete"><p class="eyebrow">Session complete</p><h2>Exam finished</h2><div class="exam-score">${correct} / ${total}</div><p>${correct} correct · ${incorrect} incorrect. Questions remain in your wrong-question set until you remove them.</p><div class="button-row" style="justify-content:center"><a class="secondary-button" href="#wrong">Review wrong questions</a><button class="primary-button" type="button" data-action="start-exam">Start another exam</button></div></div>`, seq);
    }
    const question = exam.questions[exam.index];
    const result = exam.results.get(question.id) || null;
    state.activeQuestion = question;
    const readyForNext = result && result.correct != null;
    const footer = `<div class="question-footer"><div class="question-progress"><span>Question ${exam.index + 1} of ${total}</span><div class="progress-track"><div class="progress-fill" style="width:${((exam.index + 1) / total) * 100}%"></div></div></div><div class="button-row"><button class="secondary-button" type="button" data-action="exam-prev" ${exam.index === 0 ? 'disabled' : ''}>${icon('back', 'button-icon')} Previous</button><button class="primary-button" type="button" data-action="exam-next" ${readyForNext ? '' : 'disabled'}>${exam.index === total - 1 ? 'Finish exam' : 'Next question'} ${icon('arrow', 'button-icon')}</button></div></div>`;
    setMain(`${header}<div style="max-width:950px;margin:0 auto">${renderQuestion(question, { mode: 'exam', examResult: result, footer })}</div>`, seq);
  }

  function formatDate(value) {
    if (!value) return '—';
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return String(value);
    return new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' }).format(date);
  }

  async function renderHistory(seq) {
    const data = await api('/api/history');
    if (seq !== state.routeSeq) return;
    const attempts = data.attempts || [];
    const header = pageHeader('Progress / Activity', 'Answer history', 'Every saved response appears here, including repeat attempts.', `<span class="pill accent">${attempts.length} answers</span>`);
    if (!attempts.length) return setMain(`${header}<div class="empty-state"><div class="empty-illustration">↗</div><h2>No answers saved yet</h2><p>Choose an answer in the tests to start building your practice history.</p><a class="primary-button" href="#tests">Start practicing</a></div>`, seq);
    const rows = attempts.map(attempt => {
      const outcome = attempt.correct === true ? ['Correct', 'correct'] : attempt.correct === false ? ['Incorrect', 'incorrect'] : ['Not graded', 'ungraded'];
      const written = attempt.response_text || attempt.text;
      const choice = attempt.choice || (written ? short(esc(written), 70) : 'Written response');
      return `<div class="history-row"><div class="history-main"><strong>${esc(attempt.question_title || `Question ${attempt.question_id || ''}`)}</strong><span>${esc(attempt.bank_title || '')}${attempt.section_title ? ` · ${esc(attempt.section_title)}` : ''}</span></div><div>${esc(choice)}</div><div><span class="status-label ${outcome[1]}">${outcome[0]}</span></div><div class="history-date muted">${esc(formatDate(attempt.created_at))}</div></div>`;
    }).join('');
    setMain(`${header}<div class="history-card"><div class="history-row history-head"><div>Question</div><div>Your answer</div><div>Result</div><div>When</div></div>${rows}</div>`, seq);
  }

  async function route() {
    if (!state.authenticated) return;
    const seq = ++state.routeSeq;
    const { name, params } = routeParts();
    const view = ['notes', ...practiceViews, 'wrong', 'wrong-exam', 'history'].includes(name) ? name : 'notes';
    const currentReader = document.querySelector('.reader-body[data-note-id]');
    const selectedNote = params.get('doc') || state.catalog?.notes?.[0]?.id;
    if (view === 'notes' && state.activeView === 'notes' &&
        currentReader?.dataset.noteId === selectedNote) {
      scrollToNoteTarget(params, true);
      return;
    }
    state.activeView = view;
    state.activeQuestion = null;
    renderShell(view);
    try {
      if (view === 'notes') await renderNotes(params, seq);
      if (practiceViews.includes(view)) await renderTests(params, seq, view);
      if (view === 'wrong') await renderWrong(seq);
      if (view === 'wrong-exam') await renderExam(seq);
      if (view === 'history') await renderHistory(seq);
    } catch (error) {
      if (seq === state.routeSeq && state.authenticated) errorMain(error);
    }
  }

  async function refreshCatalog() {
    state.catalog = await api('/api/catalog');
    const stats = state.catalog.stats || {};
    const attempts = document.getElementById('sidebar-attempts');
    const wrong = document.getElementById('sidebar-wrong');
    if (attempts) attempts.textContent = Number(stats.attempts || 0);
    if (wrong) wrong.textContent = Number(stats.wrong || 0);
    const count = document.querySelector('.nav-link[href="#wrong"] .nav-count');
    if (count) count.textContent = Number(stats.wrong || 0);
  }

  async function saveChoice(input) {
    if (state.busy) return;
    const questionId = input.dataset.questionId;
    const choice = input.value;
    const mode = input.dataset.mode;
    state.busy = true;
    document.querySelectorAll(`input[data-question-id="${CSS.escape(questionId)}"]`).forEach(item => { item.disabled = true; });
    try {
      const result = await api('/api/answers', { method: 'POST', body: JSON.stringify({ question_id: questionId, choice }) });
      state.retrying.delete(questionId);
      if (mode === 'exam' && state.exam) {
        state.exam.results.set(questionId, { ...result, attempt: { ...result.attempt, choice } });
        renderExam(state.routeSeq);
      } else {
        await route();
      }
      refreshCatalog().catch(() => {});
    } catch (error) {
      showToast(error.message, true);
      document.querySelectorAll(`input[data-question-id="${CSS.escape(questionId)}"]`).forEach(item => { item.disabled = false; item.checked = false; });
    } finally {
      state.busy = false;
    }
  }

  async function saveText(form) {
    if (state.busy) return;
    const questionId = form.dataset.questionId;
    const text = form.querySelector('textarea')?.value.trim();
    if (!text) return;
    state.busy = true;
    const button = form.querySelector('button[type="submit"]');
    if (button) button.disabled = true;
    try {
      const result = await api('/api/answers', { method: 'POST', body: JSON.stringify({ question_id: questionId, text }) });
      state.retrying.delete(questionId);
      if (form.dataset.mode === 'exam' && state.exam) {
        state.exam.results.set(questionId, { ...result, attempt: { ...result.attempt, response_text: text } });
        renderExam(state.routeSeq);
      } else {
        await route();
      }
      refreshCatalog().catch(() => {});
    } catch (error) {
      showToast(error.message, true);
      if (button) button.disabled = false;
    } finally {
      state.busy = false;
    }
  }

  async function saveSelfGrade(questionId, correct) {
    if (state.busy) return;
    state.busy = true;
    try {
      const result = await api('/api/self-grade', {
        method: 'POST', body: JSON.stringify({ question_id: questionId, correct }),
      });
      if (state.activeView === 'wrong-exam' && state.exam) {
        const previous = state.exam.results.get(questionId);
        state.exam.results.set(questionId, { ...previous, correct, attempt: result.attempt });
        renderExam(state.routeSeq);
      } else {
        await route();
      }
      refreshCatalog().catch(() => {});
    } catch (error) {
      showToast(error.message, true);
    } finally {
      state.busy = false;
    }
  }

  async function revealSolution(questionId) {
    if (state.busy) return;
    state.busy = true;
    try {
      const result = await api('/api/reveal', { method: 'POST', body: JSON.stringify({ question_id: questionId }) });
      state.revealedSolutions.set(questionId, result.solution_html || '');
      if (state.activeView === 'wrong-exam') renderExam(state.routeSeq);
      else await route();
    } catch (error) {
      showToast(error.message, true);
    } finally {
      state.busy = false;
    }
  }

  document.addEventListener('submit', async event => {
    if (event.target.id === 'login-form') {
      event.preventDefault();
      const form = event.target;
      const password = form.elements.password.value;
      const button = form.querySelector('button[type="submit"]');
      button.disabled = true;
      try {
        await api('/api/login', { method: 'POST', body: JSON.stringify({ password }), allowUnauthorized: true });
        state.authenticated = true;
        await refreshCatalog();
        if (!location.hash) location.hash = '#notes';
        else route();
      } catch (error) {
        renderLogin(error.status === 401 || error.status === 403 ? 'That password is incorrect.' : error.message);
      } finally {
        if (button.isConnected) button.disabled = false;
      }
    }
    if (event.target.matches('.free-response-form')) {
      event.preventDefault();
      await saveText(event.target);
    }
  });

  document.addEventListener('change', event => {
    const target = event.target;
    if (target.matches('[data-select="note"]')) location.hash = noteHash(target.value);
    if (target.matches('[data-select="bank"]')) location.hash = practiceHash(state.activeView, target.value);
    if (target.matches('input[data-question-id]')) saveChoice(target);
  });

  document.addEventListener('click', async event => {
    const topic = event.target.closest('.note-topic-link');
    if (topic && event.button === 0 && !event.metaKey && !event.ctrlKey &&
        !event.shiftKey && !event.altKey && topic.getAttribute('href') === location.hash) {
      event.preventDefault();
      scrollToNoteTarget(routeParts().params, true);
      return;
    }
    const target = event.target.closest('[data-action]');
    if (!target) return;
    const action = target.dataset.action;
    if (action === 'toggle-note-contents') {
      const open = target.closest('.notes-outline')?.classList.toggle('is-open');
      target.setAttribute('aria-expanded', String(Boolean(open)));
    }
    if (action === 'self-grade') await saveSelfGrade(target.dataset.questionId, target.dataset.correct === 'true');
    if (action === 'toggle-nav') document.getElementById('app-shell')?.classList.toggle('nav-open');
    if (action === 'close-nav') document.getElementById('app-shell')?.classList.remove('nav-open');
    if (action === 'retry-route') route();
    if (action === 'logout') {
      state.routeSeq += 1;
      try { await api('/api/logout', { method: 'POST' }); } catch (_) { /* The UI must still close. */ }
      state.authenticated = false;
      state.catalog = null;
      state.noteCache.clear();
      state.revealedSolutions.clear();
      state.retrying.clear();
      state.exam = null;
      renderLogin();
    }
    if (action === 'start-exam') {
      state.exam = null;
      if (location.hash === '#wrong-exam') route();
      else location.hash = '#wrong-exam';
    }
    if (action === 'exam-next' && state.exam) {
      state.exam.index += 1;
      renderExam(state.routeSeq);
    }
    if (action === 'exam-prev' && state.exam && state.exam.index > 0) {
      state.exam.index -= 1;
      renderExam(state.routeSeq);
    }
    if (action === 'retry-question') {
      state.retrying.add(target.dataset.questionId);
      route();
    }
    if (action === 'reveal-solution') revealSolution(target.dataset.questionId);
    if (action === 'remove-wrong') {
      target.disabled = true;
      try {
        await api(`/api/wrong/${encodeURIComponent(target.dataset.questionId)}`, { method: 'DELETE' });
        await refreshCatalog();
        await route();
        showToast('Question removed from your wrong-question set.');
      } catch (error) {
        showToast(error.message, true);
        target.disabled = false;
      }
    }
  });

  window.addEventListener('hashchange', route);
  let noteScrollFrame = 0;
  window.addEventListener('scroll', () => {
    if (noteScrollFrame) return;
    noteScrollFrame = requestAnimationFrame(() => {
      noteScrollFrame = 0;
      updateActiveNoteTopic();
    });
  }, { passive: true });

  (async () => {
    app.innerHTML = '<div class="loading-screen"><span class="spinner" aria-hidden="true"></span><span>Opening study desk…</span></div>';
    try {
      const session = await api('/api/session', { allowUnauthorized: true });
      state.authenticated = Boolean(session.authenticated);
      if (!state.authenticated) return renderLogin();
      await refreshCatalog();
      if (!location.hash) location.hash = '#notes';
      else route();
    } catch (error) {
      renderLogin(error.message);
    }
  })();
})();
