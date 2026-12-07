(() => {
  const root = document.documentElement;
  const read = key => { try { return localStorage.getItem(key); } catch { return null; } };
  const save = (key, value) => { try { localStorage.setItem(key, value); } catch { /* armazenamento opcional */ } };
  const storedTheme = read('ef-theme');
  if (storedTheme === 'light' || storedTheme === 'dark') root.dataset.theme = storedTheme;

  const storedSize = Number(read('ef-reading-size'));
  const size = Number.isFinite(storedSize) && storedSize >= 16 && storedSize <= 24 ? storedSize : 18;
  root.style.setProperty('--reading-size', `${size}px`);

  const adjust = delta => {
    const current = parseInt(root.style.getPropertyValue('--reading-size'), 10) || 18;
    const next = Math.max(16, Math.min(24, current + delta));
    root.style.setProperty('--reading-size', `${next}px`);
    save('ef-reading-size', String(next));
  };
  document.getElementById('font-down')?.addEventListener('click', () => adjust(-1));
  document.getElementById('font-up')?.addEventListener('click', () => adjust(1));
  document.getElementById('theme-toggle')?.addEventListener('click', () => {
    const current = root.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    root.dataset.theme = current === 'dark' ? 'light' : 'dark';
    save('ef-theme', root.dataset.theme);
  });

  if (document.querySelector('.chapter-body')) {
    const chapter = document.querySelector('[data-chapter]')?.dataset.chapter || '01';
    const progressKey = `ef-chapter-${chapter}-progress`;
    const bar = document.getElementById('reading-progress-bar');
    const shouldResume = new URLSearchParams(location.search).has('continuar');
    const savedProgress = Number(read(progressKey));
    let restoring = shouldResume && savedProgress > 2 && savedProgress < 98;
    let ticking = false;
    const update = () => {
      const limit = Math.max(1, document.documentElement.scrollHeight - innerHeight);
      const progress = Math.max(0, Math.min(100, Math.round(scrollY / limit * 100)));
      if (bar) bar.style.width = `${progress}%`;
      if (!restoring) save(progressKey, String(progress));
      ticking = false;
    };
    addEventListener('scroll', () => {
      if (!ticking) { requestAnimationFrame(update); ticking = true; }
    }, { passive: true });
    addEventListener('resize', update);
    addEventListener('load', () => {
      if (restoring) {
        const limit = Math.max(0, document.documentElement.scrollHeight - innerHeight);
        scrollTo({ top: limit * savedProgress / 100, behavior: 'instant' });
        restoring = false;
      }
      update();
    }, { once: true });
  }

  const resume = document.querySelector('[data-resume]');
  if (resume) {
    const chapters = Array.from({ length: 9 }, (_, i) => String(i + 1).padStart(2, '0'));
    const chapter = chapters.findLast(number => {
      const progress = Number(read(`ef-chapter-${number}-progress`));
      return progress > 2 && progress < 98;
    });
    if (chapter) {
    resume.firstChild.textContent = 'Continuar a leitura ';
    resume.href = `capitulo-${chapter}.html?continuar=1`;
    }
  }
})();
