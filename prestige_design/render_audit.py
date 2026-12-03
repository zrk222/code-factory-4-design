"""Browser-rendered design evidence for visibility, overflow, and overlap."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import url2pathname

from .critique import write_critique_receipt
from .journey import _IMAGE_AXIS_LIMIT, _IMAGE_BUDGET, _IMAGE_PIXEL_LIMIT, _PIXEL_BUDGET, _png_size


VIEWPORTS = {
    "desktop": {"width": 1440, "height": 900},
    "mobile": {"width": 390, "height": 844},
}
RENDER_SCHEMA = "prestige.render_receipt.v2"
FINDING_HELP = {
    "R_BLANK_OR_HIDDEN": "Check whether the page renders meaningful content with its normal styles and data.",
    "R_BROWSER_ERROR": "Open the route in Chromium and check whether it loads in a fresh browser.",
    "R_HORIZONTAL_OVERFLOW": "Look for a fixed-width element or unwrapped text wider than this viewport.",
    "R_HTTP_ERROR": "Check the app server and retry this route after it returns a successful response.",
    "R_NO_VISIBLE_ACTION": "Expose an enabled button or link for the primary task.",
    "R_REGION_OVERLAP": "Inspect the reported section pairs for unintended layering.",
    "R_SCREENSHOT_UNSUPPORTED": "Try a smaller capture or simplify the rendered surface.",
}

_INSPECT = """() => {
  const body = document.body;
  const style = getComputedStyle(body);
  const text = (body.innerText || '').trim();
  const ctas = [...document.querySelectorAll('button,a[href],input[type=submit]')];
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return r.width >= 1 && r.height >= 1 && s.display !== 'none' &&
      s.visibility !== 'hidden' && Number(s.opacity || 1) > 0;
  };
  const regions = [...document.querySelectorAll('body > header, body > nav, body > main, body > section, body > footer, body > [role=dialog]')]
    .filter(visible).map((el, i) => ({i, tag: el.tagName, r: el.getBoundingClientRect().toJSON()}));
  const overlaps = [];
  for (let i=0; i<regions.length; i++) for (let j=i+1; j<regions.length; j++) {
    const a=regions[i].r, b=regions[j].r;
    const w=Math.max(0, Math.min(a.right,b.right)-Math.max(a.left,b.left));
    const h=Math.max(0, Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));
    if (w*h > 64) overlaps.push(`${regions[i].tag}:${regions[i].i}/${regions[j].tag}:${regions[j].i}`);
  }
  return {
    title: document.title,
    text_chars: text.length,
    body_hidden: style.display === 'none' || style.visibility === 'hidden' || Number(style.opacity || 1) === 0,
    document_width_px: document.documentElement.scrollWidth,
    document_height_px: document.documentElement.scrollHeight,
    horizontal_overflow_px: Math.max(0, document.documentElement.scrollWidth - window.innerWidth),
    visible_actions: ctas.filter(el => visible(el) &&
      el.checkVisibility({checkOpacity: true, checkVisibilityCSS: true}) &&
      !el.matches(':disabled') && !el.closest('[aria-disabled=true], [inert]')).length,
    regions: regions.length,
    overlaps,
  };
}"""


def render_audit(target: str | Path, out_dir: Path, *, ready_selector: str | None = None) -> dict:
    target_text = str(target)
    out_dir = Path(out_dir)
    receipt = out_dir / "render-receipt.json"
    execution = {"browser": "chromium", "browser_version": None, "mode": "headless_viewports"}
    payload = {
        "schema": RENDER_SCHEMA, "target": target_text, "source_sha256": None,
        "execution": execution, "ready_selector": ready_selector,
        "passed": False,
        "viewports": [
            {"viewport": name, "size": size, "findings": ["R_AUDIT_INCOMPLETE"],
             "passed": False, "evidence": {}, "screenshot": None}
            for name, size in VIEWPORTS.items()
        ],
    }
    write_critique_receipt(payload, receipt)
    source = None
    if target_text.startswith("file://"):
        parts = urlsplit(target_text)
        if parts.netloc not in {"", "localhost"}:
            raise RuntimeError("Use a local HTML path or an HTTP app route.")
        source = Path(url2pathname(parts.path)).resolve()
    elif not target_text.startswith(("http://", "https://")):
        source = Path(target_text).resolve()
    url = source.as_uri() if source and not target_text.startswith("file://") else target_text
    payload["target"] = url
    write_critique_receipt(payload, receipt)
    try:
        from playwright.sync_api import Error, TimeoutError, sync_playwright
    except ImportError as exc:
        raise RuntimeError("Install the render extra with python -m pip install 'code-factory-4-design[render]'.") from exc

    source_sha256 = sha256(source.read_bytes()).hexdigest() if source else None
    reports = []
    try:
        playwright = sync_playwright().start()
    except Error as exc:
        raise RuntimeError("Playwright could not start. Reinstall the render extra, then retry.") from exc
    try:
        try:
            browser = playwright.chromium.launch(headless=True)
        except Error as exc:
            raise RuntimeError("Chromium could not start. Run python -m playwright install chromium, then retry.") from exc
        execution["browser_version"] = browser.version
        try:
            for name, viewport in VIEWPORTS.items():
                report = {"viewport": name, "size": viewport, "evidence": {}, "screenshot": None}
                try:
                    page = browser.new_page(viewport=viewport)
                    try:
                        report.update(_inspect_page(page, url, out_dir / f"{name}.png", ready_selector))
                    finally:
                        page.close()
                except TimeoutError:
                    report["findings"] = ["R_PAGE_TIMEOUT"]
                except Error:
                    report["findings"] = ["R_BROWSER_ERROR"]
                reports.append(report | {"passed": not report["findings"]})
        finally:
            browser.close()
    finally:
        playwright.stop()
    if source and sha256(source.read_bytes()).hexdigest() != source_sha256:
        raise RuntimeError("The input HTML changed while rendering. Rerun the audit against the current file.")
    payload.update(source_sha256=source_sha256, passed=all(item["passed"] for item in reports), viewports=reports)
    write_critique_receipt(payload, receipt)
    return payload | {"receipt_path": str(receipt)}


def _inspect_page(page, url: str, screenshot: Path, ready_selector: str | None) -> dict:
    navigations = []
    page.on("framenavigated", lambda frame: navigations.append(frame.url) if frame == page.main_frame else None)
    response = page.goto(url, wait_until="domcontentloaded" if ready_selector else "load", timeout=10_000)
    navigation_count = len(navigations)
    status = response.status if response and response.url.startswith(("http://", "https://")) else None
    if status is not None and status >= 400:
        return {"findings": ["R_HTTP_ERROR"], "evidence": {"http_status": status, "final_url": page.url}}
    if ready_selector:
        page.locator(ready_selector).first.wait_for(state="visible", timeout=5_000)
    evidence = page.evaluate(_INSPECT) | {"http_status": status, "final_url": page.url}
    findings = []
    if route_identity(url) != route_identity(page.url):
        findings.append("R_ROUTE_REDIRECT")
    if evidence["body_hidden"] or evidence["text_chars"] == 0:
        findings.append("R_BLANK_OR_HIDDEN")
    if evidence["horizontal_overflow_px"] > 1:
        findings.append("R_HORIZONTAL_OVERFLOW")
    if evidence["overlaps"]:
        findings.append("R_REGION_OVERLAP")
    if evidence["visible_actions"] == 0:
        findings.append("R_NO_VISIBLE_ACTION")
    width, height = evidence["document_width_px"], evidence["document_height_px"]
    full_page = max(width, height) <= _IMAGE_AXIS_LIMIT and width * height <= _IMAGE_PIXEL_LIMIT
    image = page.screenshot(full_page=full_page, timeout=10_000)
    if len(navigations) != navigation_count and "R_ROUTE_REDIRECT" not in findings:
        return {"evidence": {"final_url": page.url}, "findings": ["R_DOCUMENT_CHANGED"]}
    evidence["screenshot_scope"] = "full_page" if full_page else "viewport"
    try:
        if len(image) > _IMAGE_BUDGET:
            raise ValueError("Screenshot exceeds the encoded image budget")
        _png_size(image, _PIXEL_BUDGET)
    except ValueError:
        return {"evidence": evidence, "findings": [*findings, "R_SCREENSHOT_UNSUPPORTED"]}
    screenshot.write_bytes(image)
    return {"evidence": evidence, "findings": findings, "screenshot": screenshot.name,
            "screenshot_sha256": sha256(image).hexdigest()}


def route_identity(url: str):
    parts = urlsplit(url)
    if parts.scheme == "file" and parts.netloc == "localhost":
        parts = parts._replace(netloc="")
    return parts._replace(path=parts.path or "/")
