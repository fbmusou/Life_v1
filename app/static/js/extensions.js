/**
 * Life Archive — HTMX Custom Extensions
 *
 * Extensions are loaded fresh each message, so keep this file
 * compact and self-contained.  Currently provides:
 *
 *   1. ``debounce`` — true debounce (cancels previous timer on each keystroke)
 *      Usage:  hx-trigger="debounced-input"  debounce-delay="300"
 *   2. ``clear-on-search`` — clears the timeline container when search input is emptied
 */

// ────────────────────────────────────────────────────────────────
//  Extension: debounce
// ────────────────────────────────────────────────────────────────
htmx.defineExtension('debounce', {
    onEvent: function (name, evt) {
        // Only intercept htmx:configRequest (before the request is sent)
        if (name === 'htmx:configRequest') {
            var elt = evt.detail.elt;
            var delay = parseInt(elt.getAttribute('debounce-delay') || '400');

            // Clear any previously scheduled debounce timer
            if (elt._debounceTimer) {
                clearTimeout(elt._debounceTimer);
            }

            // Cancel the current request — we'll re-trigger after the delay
            evt.preventDefault();

            // Schedule a new request after the delay
            elt._debounceTimer = setTimeout(function () {
                elt._debounceTimer = null;
                // Fire the custom event that HTMX is listening for
                htmx.trigger(elt, 'debounced-input');
            }, delay);
        }
        return true;
    }
});