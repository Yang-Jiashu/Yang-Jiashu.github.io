// The illustration and HTML links work independently of this scroll effect.
(() => {
    const section = document.querySelector('#research-journey');
    if (!section || !Element.prototype.animate || !window.ResizeObserver) return;
    const stage = section.querySelector('.journey-stage');
    const map = stage.querySelector('.journey-map');
    const details = stage.querySelector('.journey-details');
    const picture = map.querySelector('picture');
    const image = picture.querySelector('img');
    const header = document.querySelector('.site-header');
    const skip = stage.querySelector('.journey-skip');
    const hint = stage.querySelector('.journey-scroll-hint');
    const reduced = matchMedia('(prefers-reduced-motion: reduce)');
    const mobile = picture.querySelector('source');
    const narrow = matchMedia(mobile.media);
    let current;

    // These animations stay paused. Their time represents 0–1000 units of scroll progress.
    function timeline(svg, vertical) {
        const effects = [];
        const axis = vertical ? 'y' : 'x';
        const merge = 928;
        const arrivals = [0];

        function animate(element, frames, delay, duration, easing = 'ease-out') {
            const effect = element.animate(frames, {delay, duration, easing, fill: 'both'});
            effect.pause();
            effects.push(effect);
        }

        function light(node, at, duration, initial = 0.46) {
            animate(node, {opacity: [initial, 1]}, at, duration);
            const mark = node.querySelector('circle');
            if (!mark) return;
            const ring = mark.cloneNode();
            ring.setAttribute('fill', 'none');
            ring.setAttribute('vector-effect', 'non-scaling-stroke');
            ring.style.transformOrigin = 'center';
            ring.style.transformBox = 'fill-box';
            node.append(ring);
            animate(ring, [
                {transform: 'scale(1)', opacity: 0},
                {transform: 'scale(1.5)', opacity: 0.9, offset: 0.2},
                {transform: 'scale(3.3)', opacity: 0}
            ], at, 102);
        }

        svg.querySelectorAll('[data-part="branch"]').forEach((branch, i) => {
            const rail = branch.querySelector('[data-part="rail"]');
            const length = rail.getTotalLength();
            const start = i * 36;
            const duration = merge - start;
            light(branch.querySelector('[data-part="heading"]'), start, 72, 0.72);
            rail.setAttribute('stroke-dasharray', length);
            animate(rail, {strokeDashoffset: [length, 0]}, start, duration, 'linear');

            // A small dot and its halo follow the leading edge in either direction.
            for (const [width, opacity] of [[15, 0.14], [5, 1]]) {
                const tip = rail.cloneNode();
                tip.setAttribute('data-part', 'tip');
                tip.setAttribute('stroke-width', width);
                tip.setAttribute('stroke-dasharray', '0.2 ' + (length + 1));
                rail.after(tip);
                animate(tip, {strokeDashoffset: [0, -length]}, start, duration, 'linear');
                animate(tip, {opacity: [0, opacity, opacity, 0], offset: [0, 0.02, 0.98, 1]}, start, duration, 'linear');
            }

            // The markers lie on the straight span. Include the curved approaches
            // in the travel distance for both the horizontal and vertical paths.
            const center = rail.getPointAtLength(length / 2)[axis];
            branch.querySelectorAll('[data-part="station"], [data-part="arrow"]').forEach(node => {
                const box = (node.querySelector('circle') || node).getBBox();
                const position = box[axis] + (vertical ? box.height : box.width) / 2;
                const arrival = start + duration * (0.5 + (position - center) / length);
                light(node, arrival - 24, 55);
                // Both paths share a column. Show its two papers when the first dot arrives.
                if (i === 0 && node.dataset.part === 'station') arrivals.push(arrival);
            });
        });
        light(svg.querySelector('[data-part="merge"]'), merge - 30, 52);
        light(svg.querySelector('[data-part="answer"]'), merge - 5, 77);
        arrivals.push(merge);
        return progress => {
            const time = progress * 1000;
            for (const effect of effects) effect.currentTime = time;
            let step = 0;
            while (step + 1 < arrivals.length && time >= arrivals[step + 1]) step++;
            section.dispatchEvent(new CustomEvent('journeystep', {detail: step}));
        };
    }

    function followScroll(vertical) {
        let seek;
        let pinned, start, distance, readingTop;
        let progress = -1;
        let frame;

        function draw() {
            frame = null;
            if (!seek) return;
            const top = (pinned ? section : map).getBoundingClientRect().top;
            section.classList.toggle('is-reading', !pinned && top < readingTop);
            const value = Math.max(0, Math.min(1, (start - top) / distance));
            if (value === progress) return;
            seek(value);
            if (pinned && (value === 1) !== skip.classList.contains('at-end')) {
                skip.classList.toggle('at-end', value === 1);
                skip.querySelector('span').textContent = value === 1 ? 'Back to start' : 'Show all';
            }
            progress = value;
        }

        function schedule() {
            if (!frame) frame = requestAnimationFrame(draw);
        }

        function measure() {
            const top = header.offsetHeight;
            const room = document.documentElement.clientHeight - top;
            const height = stage.offsetHeight;
            const free = room - details.offsetHeight;
            // On smaller displays, reserve the bottom of the viewport for the papers.
            readingTop = top + free * 0.78;
            pinned = !vertical && height <= room && CSS.supports('position', 'sticky');
            if (pinned) {
                // Native sticky positioning keeps the links still without intercepting wheel or touch events.
                start = Math.round(top + (room - height) / 2);
                distance = Math.round(Math.max(960, map.offsetWidth));
                section.style.setProperty('--dock', start + 'px');
                section.style.setProperty('--travel', distance + 'px');
            } else if (vertical) {
                // Let the tall illustration pass through the reading area, from split to merge.
                start = top + free * 0.5 - map.offsetHeight * 0.15;
                distance = map.offsetHeight * 0.76;
            } else {
                // On short displays the whole map must remain scrollable.
                start = top + free * 0.83 - map.offsetHeight / 2;
                distance = Math.max(1, free * 0.66);
            }
            section.classList.toggle('is-pinned', pinned);
            skip.hidden = !pinned;
            progress = -1;
            schedule();
        }

        skip.onclick = () => {
            const offset = start - section.getBoundingClientRect().top;
            const delta = progress === 1 ? Math.floor(-offset) : Math.ceil(distance - offset);
            window.scrollBy({top: delta, behavior: 'instant'});
        };
        section.classList.add('is-following');
        hint.hidden = false;
        const sizes = new ResizeObserver(measure);
        sizes.observe(stage);
        sizes.observe(header);
        window.addEventListener('resize', measure);
        window.addEventListener('scroll', schedule, {passive: true});
        window.addEventListener('pageshow', schedule);
        measure();
        const layer = document.createElement('div');
        return {
            mount(svg) {
                // Only the original HTML links receive input.
                svg.querySelectorAll('a').forEach(link => link.remove());
                layer.className = 'journey-motion';
                layer.setAttribute('aria-hidden', 'true');
                layer.attachShadow({mode: 'open'}).append(svg);
                picture.after(layer);
                seek = timeline(svg, vertical);
                schedule();
            },
            stop() {
                sizes.disconnect();
                window.removeEventListener('resize', measure);
                window.removeEventListener('scroll', schedule);
                window.removeEventListener('pageshow', schedule);
                cancelAnimationFrame(frame);
                layer.remove();
                section.classList.remove('is-pinned', 'is-reading', 'is-following');
                section.style.removeProperty('--dock');
                section.style.removeProperty('--travel');
                skip.onclick = null;
                skip.hidden = hint.hidden = true;
            }
        };
    }

    async function prepare() {
        current?.stop();
        current = null;
        if (reduced.matches) return;

        // Reserve the scroll distance before loading the SVG so links to later sections land correctly.
        const view = followScroll(narrow.matches);
        current = view;
        try {
            const response = await fetch(narrow.matches ? mobile.srcset : image.src);
            if (!response.ok) throw new Error('Illustration unavailable');
            const doc = new DOMParser().parseFromString(await response.text(), 'image/svg+xml');
            if (view !== current) return;
            view.mount(document.importNode(doc.documentElement, true));
        } catch {
            if (current === view) view.stop(); // Keep the complete, linked illustration.
        }
    }

    narrow.addEventListener('change', prepare);
    reduced.addEventListener('change', prepare);
    prepare();
})();
