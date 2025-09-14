// Автополлинг результата и динамический фильтр клиент‑сайд.
(async function(){
  const script = document.currentScript;
  if(!script) return;
  const submissionId = script.dataset.submission;
  const isPending = script.dataset.pending === '1';
  if(!submissionId) return;
  const API_BASE = '/api';

  const { qs, qsa } = window._ets_utils;

  async function fetchResult() {
    const r = await fetch(`${API_BASE}/result/${submissionId}`);
    return await r.json();
  }

  async function poll() {
    let tries = 0;
    while(tries < 120) { // ограничение ~6 мин при шаге 3с
      tries++;
      const data = await fetchResult();
      if(data.status !== 'PENDING') {
        // Перезагрузим страницу (проще всего)
        location.reload();
        return;
      }
      await new Promise(res=>setTimeout(res,3000));
    }
  }

  if(isPending) {
    poll();
  } else {
    initFilters();
    initCollapse();
  }

  function initFilters(){
    const buttons = qsa('.flt-btn');
    function apply(){
      const activeSev = buttons.filter(b=>b.dataset.flt==='sev' && b.dataset.active==='1').map(b=>b.dataset.value);
      const activeCat = buttons.filter(b=>b.dataset.flt==='cat' && b.dataset.active==='1').map(b=>b.dataset.value);
      qsa('.corr-container').forEach(card=>{
        const sev = card.dataset.sev;
        const cat = card.dataset.cat;
        const visible = activeSev.includes(sev) && activeCat.includes(cat);
        card.classList.toggle('hidden', !visible);
        // Подсветку строки отключим если все карточки скрыты
        const lineNo = card.dataset.line;
        updateLineHighlight(lineNo);
      });
    }
    function updateLineHighlight(lineNo){
      const lineEl = qs(`.code-line[data-line="${lineNo}"]`);
      const attached = qsa(`.corr-container[data-line="${lineNo}"]:not(.hidden)`);
      if(lineEl){
        if(attached.length === 0) lineEl.classList.remove('has-corr');
        else lineEl.classList.add('has-corr');
      }
    }
    buttons.forEach(btn=>{
      btn.addEventListener('click', ()=> {
        btn.dataset.active = btn.dataset.active === '1' ? '0' : '1';
        apply();
      });
    });
    apply();
  }


  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.toggle-file-btn').forEach(button => {
        button.addEventListener('click', function () {
            const fileSection = this.closest('.file-section');
            const codeGrid = fileSection.querySelector('.code-grid');
            
            if (codeGrid.style.display === 'none') {
                codeGrid.style.display = 'block';
                this.textContent = 'Скрыть содержимое';
            } else {
                codeGrid.style.display = 'none';
                this.textContent = 'Показать содержимое';
            }
        });
    });
});


  function initCollapse() {
    qsa('.collapse-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const line = btn.dataset.line;
        const filePath = btn.dataset.file; // ← Уникальный идентификатор файла
        const isOpen = btn.textContent === '−'; // если "−", значит, сейчас открыто → нужно закрыть
  
        // Меняем текст кнопки
        btn.textContent = isOpen ? '+' : '−';
  
        // Ищем контейнеры коррекций ТОЛЬКО в пределах того же файла
        const fileSection = btn.closest('.file-section'); // ← Родительский контейнер файла
        if (!fileSection) {
          console.warn('Не найден .file-section для кнопки', btn);
          return;
        }
  
        // Ищем все коррекции в этом файле с нужным line
        const corrContainers = qsa(`.corr-container[data-line="${line}"][data-file="${filePath}"]`, fileSection);
  
        // Переключаем видимость
        corrContainers.forEach(c => {
          c.classList.toggle('hidden', isOpen);
        });
  
        // Обновляем подсветку строки
        const lineEl = qs(`.code-line[data-line="${line}"]`, fileSection);
        if (lineEl) {
          if (isOpen) {
            lineEl.classList.remove('has-corr');
          } else {
            lineEl.classList.add('has-corr');
          }
        }
      });
    });
  }
})();
