function plandalfEvents(doc) {
    if (doc.__plandalfEvents) return;
    doc.__plandalfEvents = true;
    const boundary = '[data-plandalf-mount], #plandalf-checkout-frame, .plandalf-frame-host';
    const contain = event => {
        // Plandalf handles the Escape close request at document level.
        if (event.key !== 'Escape') event.stopPropagation();
    };
    const capture = event => {
        const root = event.target.closest?.(boundary);
        if (root) root.addEventListener(event.type, contain);
    };
    for (const name of ['keydown', 'keyup', 'keypress', 'wheel', 'touchstart', 'touchmove',
        'touchend', 'touchcancel', 'pointerdown', 'pointermove', 'pointerup', 'pointercancel']) {
        doc.addEventListener(name, capture, {capture: true, passive: true});
    }
}
plandalfEvents(document);
