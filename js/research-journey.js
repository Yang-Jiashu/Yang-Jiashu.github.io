// The diagram and the papers below it share one selected step.
(() => {
    const section = document.querySelector('#research-journey');
    if (!section) return;
    const map = section.querySelector('.journey-map');
    const details = section.querySelector('.journey-details');
    const steps = [...details.querySelectorAll('.journey-step')];
    const nodes = [...map.querySelectorAll('.journey-node')];
    let current;
    let previewing = false;
    let scrollStep = 0;
    let hoverTimer;
    let tapped;

    function select(index) {
        const preview = index !== scrollStep;
        if (index === current && preview === previewing) return;
        current = index;
        previewing = preview;
        for (const step of steps) {
            step.classList.toggle('is-current', Number(step.dataset.step) === index);
        }
        const drawing = map.querySelector('.journey-motion')?.shadowRoot;
        for (const node of nodes) {
            const selected = Number(node.dataset.step) === index;
            node.classList.toggle('is-current', selected);
            const group = drawing?.querySelector(`use[href="#${node.dataset.work}"]`)?.parentElement;
            if (selected && preview) group?.style.setProperty('opacity', '1', 'important');
            else group?.style.removeProperty('opacity');
        }
    }

    section.addEventListener('journeystep', event => {
        clearTimeout(hoverTimer);
        tapped = null;
        scrollStep = event.detail;
        select(scrollStep);
    });

    for (const node of nodes) {
        const index = Number(node.dataset.step);
        // Wait briefly so crossing another node on the way to a paper doesn't replace the links.
        node.addEventListener('pointermove', event => {
            if (event.pointerType !== 'mouse') return;
            clearTimeout(hoverTimer);
            hoverTimer = setTimeout(() => select(index), 180);
        });
        node.addEventListener('pointerleave', () => clearTimeout(hoverTimer));
        node.addEventListener('focusin', () => select(index));
        node.addEventListener('keydown', event => {
            if (event.key !== 'ArrowDown') return;
            event.preventDefault();
            details.querySelector(`[data-entry="${node.dataset.work}"] a`)?.focus();
        });
    }

    // Touch previews on the first tap and follows the primary link on the second.
    let firstTap;
    document.addEventListener('pointerdown', event => {
        const node = event.target.closest('.journey-node');
        firstTap = event.pointerType !== 'mouse' && node !== tapped ? node : null;
        if (!node || event.pointerType === 'mouse') tapped = null;
    });
    map.addEventListener('click', event => {
        const node = event.target.closest('.journey-node');
        if (node && node === firstTap && event.detail && section.classList.contains('is-following')) {
            event.preventDefault();
            select(Number(node.dataset.step));
            tapped = node;
        }
        firstTap = null;
    });
    section.addEventListener('keydown', event => {
        if (event.key !== 'Escape') return;
        const work = event.target.closest('.journey-work');
        if (work) map.querySelector(`[data-work="${work.dataset.entry}"] a`).focus();
        else select(scrollStep);
    });

    select(0);
    section.querySelector('.journey-hint').hidden = false;
})();
