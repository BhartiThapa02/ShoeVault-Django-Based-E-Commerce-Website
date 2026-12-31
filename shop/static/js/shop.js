/* ShoeVault: slide-in cart, menus, photo gallery and filters. Everything also works without JavaScript. */
(function () {
    'use strict';

    const STORAGE_KEY = 'shoevault_cart';
    const $ = (selector, root = document) => root.querySelector(selector);
    const drawer = document.getElementById('cart-drawer');

    /* ---------------------------------------------------------------- Cart copy in the browser
       The server's cart is always the real one. The browser keeps a copy only so the cart can
       be refilled after the server session expires. */
    function readCopy() {
        try { return JSON.parse(localStorage.getItem(STORAGE_KEY)) || {}; } catch (e) { return {}; }
    }
    function saveCopy(cart) {
        try { localStorage.setItem(STORAGE_KEY, JSON.stringify(cart)); } catch (e) { /* private browsing */ }
    }
    function csrfToken() {
        const cookie = document.cookie.split('; ').find((c) => c.startsWith('csrftoken='));
        return cookie ? cookie.slice(10) : $('meta[name="csrf-token"]').content;
    }

    function showCart(data) {
        $('[data-cart-drawer]').innerHTML = data.html;
        document.querySelectorAll('[data-cart-count]').forEach((badge) => {
            badge.textContent = data.count;
            badge.hidden = !data.count;
        });
        saveCopy(data.cart);
        showDrawerError([data.error, ...data.notices].filter(Boolean).join(' '));
    }

    function showDrawerError(text) {
        const box = $('[data-drawer-error]');
        box.textContent = text;
        box.hidden = !text;
    }

    async function send(url, body) {
        const response = await fetch(url, {
            method: 'POST',
            headers: { 'X-CSRFToken': csrfToken(), 'X-Requested-With': 'XMLHttpRequest' },
            body,
        });
        // 409 means "not possible", for example sold out. It still carries the current cart.
        if (!response.ok && response.status !== 409) throw new Error(response.status);
        return response.json();
    }

    function open(dialog) {
        if (!dialog.open) dialog.showModal();
    }

    let busy = false;
    document.addEventListener('submit', async (event) => {
        const form = event.target;
        if (form.matches('[data-once]')) {
            // Stop a double click from sending the form twice
            if (form.dataset.sent) event.preventDefault();
            form.dataset.sent = 'yes';
            return;
        }
        if (!form.matches('[data-cart-form]')) return;
        event.preventDefault();
        if (busy) return;
        busy = true;
        const body = new FormData(form);
        const button = event.submitter;
        if (button && button.name) body.set(button.name, button.value);
        const focusAfter = drawer.contains(form) && button ? button.getAttribute('aria-label') : null;
        try {
            // getAttribute, because a button named "action" hides form.action
            showCart(await send(form.getAttribute('action'), body));
            const sizes = form.closest('[data-sizes]');
            if (sizes) sizes.hidden = true;
        } catch (e) {
            showDrawerError('That did not work. Check your connection, refresh the page and try again.');
        } finally {
            busy = false;
        }
        open(drawer);
        if (focusAfter) {
            const same = [...drawer.querySelectorAll('button')].find((b) => b.getAttribute('aria-label') === focusAfter && !b.disabled);
            (same || $('[data-close]', drawer)).focus();
        }
    });

    /* ---------------------------------------------------------------- Clicks */
    document.addEventListener('click', (event) => {
        if (event.target.matches('dialog[open]')) { // the dark area around a dialog
            event.target.close();
            return;
        }
        const target = event.target.closest('[data-open], [data-close], [data-dismiss], [data-show-sizes], [data-photo], [data-toggle]');
        if (!target) return;

        if (target.matches('[data-open]')) {
            if (event.ctrlKey || event.metaKey || event.shiftKey) return; // open the link in a new tab
            event.preventDefault();
            const dialog = document.getElementById(target.dataset.open);
            if (dialog === drawer) showDrawerError('');
            open(dialog);
            if (target.dataset.focus) document.getElementById(target.dataset.focus).focus();
        } else if (target.matches('[data-close]')) {
            target.closest('dialog').close();
        } else if (target.matches('[data-dismiss]')) {
            target.parentElement.remove();
        } else if (target.matches('[data-toggle]')) {
            const hidden = document.getElementById(target.dataset.toggle).classList.toggle('hidden');
            target.setAttribute('aria-expanded', String(!hidden));
        } else if (target.matches('[data-show-sizes]')) {
            if (event.ctrlKey || event.metaKey || event.shiftKey) return;
            event.preventDefault();
            const sizes = $('[data-sizes]', target.closest('[data-card]'));
            document.querySelectorAll('[data-sizes]').forEach((other) => { if (other !== sizes) other.hidden = true; });
            sizes.hidden = !sizes.hidden;
            if (!sizes.hidden) $('button:not(:disabled)', sizes).focus();
        } else if (target.matches('[data-photo]')) {
            const gallery = target.closest('[data-gallery]');
            $('[data-main-photo]', gallery).src = target.dataset.photo;
            gallery.querySelectorAll('[data-photo]').forEach((b) => b.setAttribute('aria-pressed', String(b === target)));
        }
    });

    document.addEventListener('keydown', (event) => {
        // role="button" links must also react to the space bar
        if (event.key === ' ' && event.target.matches('[data-show-sizes]')) {
            event.preventDefault();
            event.target.click();
        }
        if (event.key === 'Escape') {
            const sizes = event.target.closest && event.target.closest('[data-sizes]');
            if (sizes) {
                sizes.hidden = true;
                $('[data-show-sizes]', sizes.closest('[data-card]')).focus();
            }
        }
    });

    document.addEventListener('change', (event) => {
        if (event.target.matches('[data-autosubmit]')) event.target.form.requestSubmit();
        if (event.target.matches('[data-stock]')) {
            const left = Number(event.target.dataset.stock);
            $('[data-stock-note]').textContent = left <= 5
                ? `Only ${left} left in UK size ${event.target.value}.`
                : `UK size ${event.target.value} is in stock.`;
        }
    });

    /* ---------------------------------------------------------------- Homepage slider */
    function startHero(hero) {
        const slides = [...hero.querySelectorAll('[data-slide]')];
        const dots = [...hero.querySelectorAll('[data-hero-dot]')];
        const pause = $('[data-hero-pause]', hero);
        const SECONDS = 6;
        let current = 0;
        let paused = matchMedia('(prefers-reduced-motion: reduce)').matches;
        let hovering = false;

        function show(index) {
            current = (index + slides.length) % slides.length;
            slides.forEach((slide, i) => {
                slide.toggleAttribute('data-active', i === current);
                slide.inert = i !== current;
            });
            dots.forEach((dot, i) => {
                if (i === current) dot.setAttribute('aria-current', 'true');
                else dot.removeAttribute('aria-current');
            });
            restart();
        }

        let timer;
        function restart() {
            clearTimeout(timer);
            const waiting = paused || hovering || document.hidden || hero.contains(document.activeElement);
            if (!waiting) timer = setTimeout(() => show(current + 1), SECONDS * 1000);
        }

        function setPaused(value) {
            paused = value;
            pause.setAttribute('aria-label', paused ? 'Play slides' : 'Pause slides');
            $('[data-icon-pause]', pause).toggleAttribute('hidden', paused);
            $('[data-icon-play]', pause).toggleAttribute('hidden', !paused);
            restart();
        }

        $('[data-hero-controls]', hero).hidden = false;
        $('[data-hero-prev]', hero).addEventListener('click', () => show(current - 1));
        $('[data-hero-next]', hero).addEventListener('click', () => show(current + 1));
        dots.forEach((dot, i) => dot.addEventListener('click', () => show(i)));
        pause.addEventListener('click', () => setPaused(!paused));
        hero.addEventListener('mouseenter', () => { hovering = true; restart(); });
        hero.addEventListener('mouseleave', () => { hovering = false; restart(); });
        hero.addEventListener('focusin', restart);
        hero.addEventListener('focusout', () => setTimeout(restart));
        document.addEventListener('visibilitychange', restart);

        let startX = null;
        hero.addEventListener('touchstart', (e) => { startX = e.touches[0].clientX; }, { passive: true });
        hero.addEventListener('touchend', (e) => {
            const moved = startX === null ? 0 : e.changedTouches[0].clientX - startX;
            startX = null;
            if (Math.abs(moved) > 50) show(current + (moved < 0 ? 1 : -1));
        });
        setPaused(paused);
    }
    const hero = $('[data-hero]');
    if (hero && $('[data-hero-controls]', hero)) startHero(hero);

    // The header is see-through only while it lies on the photo
    const overHero = $('.over-hero');
    if (overHero) {
        const update = () => overHero.classList.toggle('at-top', scrollY < innerHeight / 3);
        addEventListener('scroll', update, { passive: true });
        update();
    }

    /* ---------------------------------------------------------------- Start */
    window.addEventListener('pageshow', (event) => {
        if (event.persisted) location.reload(); // Back button: do not show an old cart
    });

    const known = JSON.parse(document.getElementById('cart-known').textContent);
    const copy = readCopy();
    if (known) {
        saveCopy(JSON.parse(document.getElementById('cart-data').textContent));
    } else if (Object.keys(copy).length) {
        send('/api/sync-cart/', JSON.stringify({ cart: copy })).then((data) => {
            showCart(data);
            if (location.pathname === '/cart/' && data.count) location.reload();
        }).catch(() => {});
    }
})();
