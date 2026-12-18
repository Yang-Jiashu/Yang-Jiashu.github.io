// Animate a decorative copy of the current SVG. The picture, hit areas and links stay in place.
(() => {
    const map = document.querySelector('.journey-map');
    const replay = document.querySelector('.journey-replay');
    if (!map || !replay || !window.IntersectionObserver || !Element.prototype.animate) return;
    const picture = map.querySelector('picture');
    const image = picture.querySelector('img');
    const reduced = matchMedia('(prefers-reduced-motion: reduce)');
    let played = false;
    let currentSource;
    let observer;
    let activeLayer;

    function timeline(svg) {
        const animations = [];
        const part = name => svg.querySelector(`[data-part="${name}"]`);
        const mergeTime = 3960;

        function animate(element, frames, delay, duration, easing = 'ease-out') {
            const animation = element.animate(frames, {delay, duration, easing, fill: 'both'});
            animation.pause();
            animations.push(animation);
        }

        function light(node, time, duration = 320) {
            animate(node, {opacity: [0.28, 1]}, time, duration);
            const mark = node.querySelector('circle');
            if (!mark) return;
            const ring = mark.cloneNode();
            ring.setAttribute('fill', 'none');
            ring.setAttribute('vector-effect', 'non-scaling-stroke');
            ring.style.transformOrigin = 'center';
            ring.style.transformBox = 'fill-box';
            node.append(ring);
            animate(ring, {transform: ['scale(1)', 'scale(3.3)'], opacity: [0.95, 0]}, time, 590);
        }

        animate(part('question'), {opacity: [0.8, 1]}, 0, 290);
        light(part('split'), 230);
        svg.querySelectorAll('[data-part="branch"]').forEach((branch, i) => {
            const rail = branch.querySelector('[data-part="rail"]');
            const length = rail.getTotalLength();
            const start = 380 + i * 210;
            const duration = mergeTime - start;
            light(branch.querySelector('[data-part="heading"]'), start - 140);
            rail.setAttribute('stroke-dasharray', length);
            animate(rail, {strokeDashoffset: [length, 0]}, start, duration, 'linear');

            // Two round, short dashes follow the leading edge of the growing line.
            for (const [width, opacity] of [[15, 0.14], [5, 1]]) {
                const tip = rail.cloneNode();
                tip.setAttribute('data-part', 'tip');
                tip.setAttribute('stroke-width', width);
                tip.setAttribute('stroke-dasharray', '0.2 ' + (length + 1));
                rail.after(tip);
                animate(tip, {strokeDashoffset: [0, -length]}, start, duration, 'linear');
                animate(tip, {opacity: [0, opacity, opacity, 0], offset: [0, 0.02, 0.98, 1]}, start, duration, 'linear');
            }

            // All markers lie on the straight span. Measure from its midpoint so
            // the two curved approaches take their true share of the travel time.
            const axis = svg.viewBox.baseVal.width > svg.viewBox.baseVal.height ? 'x' : 'y';
            const center = rail.getPointAtLength(length / 2)[axis];
            branch.querySelectorAll('[data-part="station"], [data-part="arrow"]').forEach(node => {
                const box = (node.querySelector('circle') || node).getBBox();
                const position = box[axis] + (axis === 'x' ? box.width : box.height) / 2;
                const arrival = start + duration * (0.5 + (position - center) / length);
                light(node, arrival - 65, 270);
            });
        });
        light(part('merge'), mergeTime - 80);
        light(part('answer'), mergeTime + 40, 620);
        return animations;
    }

    async function prepare() {
        const source = reduced.matches ? '' : image.currentSrc;
        if (source === currentSource) return;
        currentSource = source;
        observer?.disconnect();
        replay.hidden = true;
        replay.onclick = null;
        activeLayer?.remove();
        activeLayer = null;
        if (!source) return;

        const layer = document.createElement('div');
        activeLayer = layer;
        try {
            const response = await fetch(source);
            if (!response.ok) return;
            const doc = new DOMParser().parseFromString(await response.text(), 'image/svg+xml');
            if (layer !== activeLayer || !doc.querySelector('[data-part="answer"]')) return;

            // Isolate the SVG's styles and IDs. Only the original HTML links receive input.
            const svg = document.importNode(doc.documentElement, true);
            svg.querySelectorAll('a').forEach(link => link.remove());
            layer.className = 'journey-motion';
            layer.setAttribute('aria-hidden', 'true');
            layer.attachShadow({mode: 'open'}).append(svg);
            picture.after(layer);
            const animations = timeline(svg);
            layer.hidden = played;
            const last = animations.at(-1);
            last.onfinish = () => { if (last.playState === 'finished') layer.hidden = true; };

            function play() {
                played = true;
                observer?.disconnect();
                layer.hidden = false;
                for (const animation of animations) {
                    animation.currentTime = 0;
                    animation.play();
                }
            }

            replay.onclick = play;
            replay.hidden = false;
            if (!played) {
                // Recheck the visible fraction after rotation, even within the same layout.
                observer = new IntersectionObserver(entries => {
                    const entry = entries.at(-1);
                    const visible = Math.min(0.65 * entry.boundingClientRect.height, 0.55 * window.innerHeight);
                    if (!played && layer === activeLayer && entry.intersectionRect.height >= visible) play();
                }, {threshold: Array.from({length: 14}, (_, i) => i / 20)});
                observer.observe(map);
            }
        } catch {
            layer.remove(); // Keep the complete, linked illustration if motion is unavailable.
        }
    }

    image.addEventListener('load', prepare);
    reduced.addEventListener('change', prepare);
    if (image.complete) prepare();
})();
