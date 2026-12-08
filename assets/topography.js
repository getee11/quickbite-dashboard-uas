// Mount the official React Bits build in an isolated, transparent iframe.
// Pointer events are relayed from Streamlit so the iframe never blocks charts.
export function mountTopography(main) {
  const doc = main?.ownerDocument;
  const win = doc?.defaultView;
  if (!doc || !win) return () => {};

  const frame = doc.createElement('iframe');
  frame.className = 'qb-topography-frame';
  frame.title = 'QuickBite interactive topography background';
  frame.setAttribute('aria-hidden', 'true');
  frame.tabIndex = -1;
  frame.src = `${win.location.origin}/app/static/topography/topography.html`;
  frame.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;border:0;z-index:0;pointer-events:none;background:transparent';
  main.prepend(frame);

  let ready = false;
  let disposed = false;
  const forward = event => {
    const target = frame.contentWindow;
    if (!ready || !target) return;
    const forwarded = new target.PointerEvent(event.type, {
      bubbles: true,
      cancelable: true,
      pointerId: event.pointerId || 1,
      pointerType: event.pointerType || 'mouse',
      isPrimary: event.isPrimary ?? true,
      clientX: event.clientX,
      clientY: event.clientY,
      button: event.button,
      buttons: event.buttons,
      pressure: event.pressure,
    });
    if (event.type === 'pointerleave') {
      target.document.documentElement.dispatchEvent(forwarded);
    } else {
      target.dispatchEvent(forwarded);
    }
  };
  const onLoad = () => { ready = true; };
  frame.addEventListener('load', onLoad);
  main.addEventListener('pointermove', forward, { passive: true });
  main.addEventListener('pointerdown', forward, { passive: true });
  main.addEventListener('pointerup', forward, { passive: true });
  main.addEventListener('pointercancel', forward, { passive: true });
  main.addEventListener('pointerleave', forward);

  return () => {
    if (disposed) return;
    disposed = true;
    ready = false;
    frame.removeEventListener('load', onLoad);
    main.removeEventListener('pointermove', forward);
    main.removeEventListener('pointerdown', forward);
    main.removeEventListener('pointerup', forward);
    main.removeEventListener('pointercancel', forward);
    main.removeEventListener('pointerleave', forward);
    frame.remove();
  };
}
