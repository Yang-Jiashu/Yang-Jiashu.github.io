// The diagram and its links are static. This layer adds previews for hover, focus and touch.
(() => {
    const map = document.querySelector('.journey-map');
    if (!map) return;

    const header = document.querySelector('.site-header');
    let active;
    let firstTap;
    let hovered;
    let hoverTimer;

    function placePreview() {
        if (!active) return;
        const preview = active.querySelector('.journey-preview');
        const box = active.getBoundingClientRect();
        const width = preview.offsetWidth;
        const center = box.left + box.width / 2;
        const left = Math.max(12, Math.min(center - width / 2, document.documentElement.clientWidth - width - 12));
        preview.style.left = (left - box.left) + 'px';
        preview.style.setProperty('--tip', (center - left) + 'px');

        // Keep the opposite row clear when there is room outside the diagram.
        preview.style.removeProperty('--space');
        const above = box.top - header.getBoundingClientRect().bottom;
        const below = document.documentElement.clientHeight - box.bottom;
        const height = preview.offsetHeight + 4;
        const upperRow = box.top + box.height / 2 < map.getBoundingClientRect().top + map.offsetHeight / 2;
        const useAbove = above >= height && below >= height ? upperRow : above > below;
        preview.classList.toggle('is-above', useAbove);
        preview.style.setProperty('--space', Math.max(120, (useAbove ? above : below) - 15) + 'px');
    }

    function setPreview(node, visible) {
        node.classList.toggle('is-active', visible);
        node.querySelector('.journey-preview').hidden = !visible;
        // Emphasize even an upcoming stop without moving either path.
        const drawing = map.querySelector('.journey-motion')?.shadowRoot;
        const group = drawing?.querySelector(`use[href="#${node.dataset.work}"]`)?.parentElement;
        if (visible) group?.style.setProperty('opacity', '1', 'important');
        else group?.style.removeProperty('opacity');
    }

    function closePreview() {
        clearTimeout(hoverTimer);
        if (!active) return;
        setPreview(active, false);
        active = null;
    }

    function dismiss() {
        if (active && active.contains(document.activeElement)) {
            active.querySelector('.journey-target').focus({ preventScroll: true });
        }
        closePreview();
    }

    function showPreview(node) {
        clearTimeout(hoverTimer);
        if (active === node) return;
        closePreview();
        active = node;
        setPreview(node, true);
        placePreview();
    }

    for (const node of map.querySelectorAll('.journey-node')) {
        node.querySelector('.journey-dismiss').addEventListener('click', dismiss);
        // Scrolling a node under a stationary cursor shouldn't cover the animation.
        node.addEventListener('pointermove', event => {
            if (event.pointerType !== 'mouse' || hovered === node) return;
            hovered = node;
            // Allow diagonal movement from a narrow node to the wider list of papers.
            if (active && node !== active) {
                clearTimeout(hoverTimer);
                hoverTimer = setTimeout(() => showPreview(node), 140);
            } else {
                showPreview(node);
            }
        });
        node.addEventListener('pointerleave', event => {
            if (event.pointerType !== 'mouse') return;
            hovered = null;
            if (!active) return;
            clearTimeout(hoverTimer);
            if (!active.querySelector(':focus-visible')) hoverTimer = setTimeout(closePreview, 140);
        });
        node.addEventListener('focusin', () => showPreview(node));
        node.addEventListener('focusout', event => {
            if (active === node && !node.contains(event.relatedTarget)) closePreview();
        });
    }

    // Save the state before touch-generated focus. The next tap can follow any link.
    document.addEventListener('pointerdown', event => {
        if (active && !active.contains(event.target)) closePreview();
        const target = event.target.closest('.journey-target');
        firstTap = event.pointerType !== 'mouse' && !active ? target : null;
    });
    map.addEventListener('click', event => {
        if (event.target === firstTap && event.detail > 0) {
            event.preventDefault();
            showPreview(firstTap.closest('.journey-node'));
        }
        firstTap = null;
    });
    document.addEventListener('keydown', event => {
        if (active && event.key === 'Escape') dismiss();
    });
    window.addEventListener('resize', placePreview);
    window.addEventListener('scroll', () => {
        if (!active) return;
        if (active.matches(':focus-within')) return placePreview();
        hovered = null;
        closePreview();
    }, {passive: true});
    document.querySelector('.journey-hint').hidden = false;
})();
