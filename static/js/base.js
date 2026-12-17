(function() {
    function getCSRF() {
        const el = document.querySelector('[name=csrfmiddlewaretoken]');
        return el ? el.value : '';
    }

    function showToast(message, type) {
        const stack = document.getElementById('toast-stack');
        if (!stack) return;
        const toast = document.createElement('div');
        toast.className = 'cart-toast ' + (type === 'error' || type === 'danger' ? 'error' : 'success');
        toast.textContent = message;
        toast.style.position = 'relative';
        toast.style.transform = 'translateX(120%)';
        stack.appendChild(toast);
        requestAnimationFrame(function() {
            toast.style.transform = 'translateX(0)';
        });
        setTimeout(function() {
            toast.style.transform = 'translateX(120%)';
            setTimeout(function() { toast.remove(); }, 300);
        }, 3000);
    }

    function updateBadge(count) {
        const badge = document.getElementById('cart-count-badge');
        if (!badge) return;
        badge.textContent = count;
        badge.style.display = count > 0 ? '' : 'none';
    }

    function renderSearchSuggestions(items) {
        if (!window.searchSuggestionsBox) return;
        window.searchSuggestionsBox.replaceChildren();
        if (!items.length) {
            const empty = document.createElement('div');
            empty.className = 'empty';
            empty.textContent = 'No suggestions found.';
            window.searchSuggestionsBox.appendChild(empty);
            window.searchSuggestionsBox.classList.add('show');
            return;
        }
        items.forEach(function(item) {
            const link = document.createElement('a');
            const safeUrl = (typeof item.url === 'string' && item.url.startsWith('/')) ? item.url : '#';
            link.setAttribute('href', safeUrl);

            const titleEl = document.createElement('strong');
            titleEl.textContent = item.title || '';
            link.appendChild(titleEl);

            if (item.brand) {
                link.appendChild(document.createTextNode(' '));
                const brandEl = document.createElement('span');
                brandEl.style.color = '#555';
                brandEl.style.fontSize = '12px';
                brandEl.textContent = '(' + item.brand + ')';
                link.appendChild(brandEl);
            }

            const priceEl = document.createElement('div');
            priceEl.style.fontSize = '12px';
            priceEl.style.color = '#777';
            priceEl.textContent = '$' + (item.price || '0.00');
            link.appendChild(priceEl);

            window.searchSuggestionsBox.appendChild(link);
        });
        window.searchSuggestionsBox.classList.add('show');
    }

    function hideSearchSuggestions() {
        if (!window.searchSuggestionsBox) return;
        window.searchSuggestionsBox.classList.remove('show');
        window.searchSuggestionsBox.replaceChildren();
    }

    function initSearchSuggestions() {
        const searchInput = document.getElementById('site-search-input');
        window.searchSuggestionsBox = document.getElementById('search-suggestions');
        if (!searchInput || !window.searchSuggestionsBox || !window.suggestionsUrl) return;

        let searchTimeout = null;
        searchInput.addEventListener('input', function() {
            const query = this.value.trim();
            clearTimeout(searchTimeout);
            if (!query) {
                hideSearchSuggestions();
                return;
            }
            searchTimeout = setTimeout(function() {
                fetch(window.suggestionsUrl + '?q=' + encodeURIComponent(query), {
                    headers: { 'X-Requested-With': 'XMLHttpRequest' },
                })
                .then(function(res) { return res.json(); })
                .then(function(data) {
                    renderSearchSuggestions(data.suggestions || []);
                })
                .catch(function() {
                    hideSearchSuggestions();
                });
            }, 250);
        });

        document.addEventListener('click', function(event) {
            if (!searchInput.contains(event.target) && !window.searchSuggestionsBox.contains(event.target)) {
                hideSearchSuggestions();
            }
        });
    }

    function initAjaxForms() {
        document.addEventListener('submit', function(event) {
            const form = event.target;
            if (!form.action || form.hasAttribute('data-no-ajax')) return;
            const action = form.action;
            const isCart = action.includes('/cart/add/');
            const isWishlist = action.includes('/wishlist/toggle/') || action.includes('/toggle_wishlist');
            if (!isCart && !isWishlist) return;

            event.preventDefault();
            const btn = form.querySelector('button[type="submit"]');
            const originalText = btn ? btn.textContent : '';
            let updatedLabel = false;
            if (btn) { btn.disabled = true; btn.textContent = isCart ? 'Adding...' : 'Updating...'; }

            const formData = new FormData(form);
            fetch(form.action, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': formData.get('csrfmiddlewaretoken') || getCSRF(),
                },
                body: formData,
            })
            .then(function(res) {
                if (res.redirected) {
                    window.location.href = res.url;
                    return null;
                }
                const contentType = res.headers.get('content-type') || '';
                if (!res.ok || !contentType.includes('application/json')) {
                    throw new Error('Unexpected server response');
                }
                return res.json();
            })
            .then(function(data) {
                if (!data) return;
                if (data.success) {
                    showToast('✓ ' + data.message, 'success');
                    if (isCart && data.cart_count !== undefined) {
                        updateBadge(data.cart_count);
                    }
                    if (isWishlist && btn) {
                        btn.classList.toggle('active', data.in_wishlist);
                        if (data.button_label) {
                            btn.textContent = data.button_label;
                            updatedLabel = true;
                        }
                    }
                } else {
                    showToast('✗ ' + data.message, 'error');
                }
            })
            .catch(function() {
                showToast('Something went wrong. Please try again.', 'error');
            })
            .finally(function() {
                if (btn) {
                    btn.disabled = false;
                    if (!updatedLabel) {
                        btn.textContent = originalText;
                    }
                }
            });
        });
    }

    function initMessages() {
        if (!window._djangoMessages || !window._djangoMessages.length) return;
        window._djangoMessages.forEach(function(msg, i) {
            setTimeout(function() {
                const prefix = (msg.type === 'error' || msg.type === 'danger') ? '✗ ' : '✓ ';
                showToast(prefix + msg.text, msg.type);
            }, i * 200);
        });
    }

    function initCookieConsent() {
        const panel = document.getElementById('cookie-consent');
        const analyticsInput = document.getElementById('cookie-analytics');
        const marketingInput = document.getElementById('cookie-marketing');
        const status = document.getElementById('cookie-consent-status');
        const settingsButtons = document.querySelectorAll('#open-cookie-settings, #open-cookie-settings-inline');
        if (!panel || !analyticsInput || !marketingInput || !status) return;

        const storageKey = 'shopvault.cookie-preferences.v1';

        function readPreferences() {
            let saved;
            try {
                saved = window.localStorage.getItem(storageKey);
            } catch (error) {
                console.error('Unable to read cookie preferences from browser storage.', error);
                status.textContent = 'Your browser does not allow preferences to be read. You can still choose for this visit.';
                status.hidden = false;
                return null;
            }
            if (!saved) return null;

            try {
                const preferences = JSON.parse(saved);
                if (
                    preferences.version !== 1 ||
                    typeof preferences.analytics !== 'boolean' ||
                    typeof preferences.marketing !== 'boolean'
                ) {
                    console.warn('Saved cookie preferences have an unsupported format.');
                    return null;
                }
                return preferences;
            } catch (error) {
                console.error('Unable to parse saved cookie preferences.', error);
                return null;
            }
        }

        function applyPreferences(preferences) {
            analyticsInput.checked = Boolean(preferences && preferences.analytics);
            marketingInput.checked = Boolean(preferences && preferences.marketing);
        }

        function savePreferences(analytics, marketing) {
            const preferences = {
                version: 1,
                analytics: analytics,
                marketing: marketing,
                savedAt: new Date().toISOString(),
            };
            try {
                window.localStorage.setItem(storageKey, JSON.stringify(preferences));
            } catch (error) {
                console.error('Unable to save cookie preferences to browser storage.', error);
                status.textContent = 'We could not save your choice. Check your browser storage settings and try again.';
                status.hidden = false;
                return;
            }
            status.hidden = true;
            panel.hidden = true;
        }

        const savedPreferences = readPreferences();
        applyPreferences(savedPreferences);
        panel.hidden = Boolean(savedPreferences);

        document.getElementById('cookie-necessary').addEventListener('click', function() {
            savePreferences(false, false);
        });
        document.getElementById('cookie-save').addEventListener('click', function() {
            savePreferences(analyticsInput.checked, marketingInput.checked);
        });
        document.getElementById('cookie-accept-all').addEventListener('click', function() {
            applyPreferences({ analytics: true, marketing: true });
            savePreferences(true, true);
        });
        settingsButtons.forEach(function(settingsButton) {
            settingsButton.addEventListener('click', function() {
                applyPreferences(readPreferences());
                panel.hidden = false;
                analyticsInput.focus();
            });
        });
    }

    function initImageFallbacks() {
        const fallback = 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600" viewBox="0 0 600 600"><rect width="600" height="600" fill="#f3f5f8"/><path d="M0 470L210 260l115 115 75-75 200 170v130H0z" fill="#dde3ec"/><circle cx="430" cy="175" r="58" fill="#f4b860"/><text x="300" y="540" text-anchor="middle" font-family="Arial,sans-serif" font-size="28" fill="#697586">ShopVault</text></svg>');
        document.querySelectorAll('img').forEach(function(image) {
            image.addEventListener('error', function() {
                if (image.src !== fallback) {
                    image.src = fallback;
                    image.alt = image.alt || 'Product image unavailable';
                }
            }, { once: true });
        });
    }

    function init() {
        initMessages();
        initCookieConsent();
        initSearchSuggestions();
        initAjaxForms();
        initImageFallbacks();
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
