from pathlib import Path
import http.server
import socketserver
import threading
from playwright.sync_api import sync_playwright

import functools
PORT = 9988
site_dir = str(Path(__file__).parent.parent / 'site')
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=site_dir)

class QuietServer(socketserver.TCPServer):
    allow_reuse_address = True
    def log_message(self, format, *args):
        pass

httpd = QuietServer(("", PORT), handler)
t = threading.Thread(target=httpd.serve_forever, daemon=True)
t.start()

with sync_playwright() as p:
    try:
        b = p.chromium.launch(channel="msedge", args=['--no-sandbox'])
    except Exception:
        b = p.chromium.launch(channel="chrome", args=['--no-sandbox'])
    page = b.new_page(viewport={'width': 1280, 'height': 900})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    
    # Test HiFi project page
    page.goto(f'http://localhost:{PORT}/projects/hifi/', wait_until='networkidle')
    page.wait_for_timeout(800)
    
    # Assert title, status, and download link
    assert "HiFi" in page.title()
    assert page.locator('#project-live-link').is_visible()
    action_href = page.locator('#project-live-link').get_attribute('href')
    action_text = page.locator('#project-live-link').inner_text()
    assert "github.com/saferill/HiFi/releases/tag/v2.3.0" in action_href, f"Unexpected link: {action_href}"
    assert "Download HiFi" in action_text, f"Unexpected text: {action_text}"
    
    # Assert case study cards
    case_study = page.locator('text=Engineering Case Study & Technical Solutions')
    assert case_study.is_visible(), "Case study heading not visible"
    assert page.get_by_role("heading", name="Syllable-Level Real-Time Synced Lyrics").is_visible()
    assert page.get_by_role("heading", name="Smart Chunked Offline Audio Caching").is_visible()
    assert page.get_by_role("heading", name="Windows Distribution Optimization").is_visible()
    
    # Test bilingual switch
    page.locator('button[data-language="id"]').click()
    page.wait_for_timeout(600)
    
    # Verify Indonesian translations
    id_action_text = page.locator('#project-live-link').inner_text()
    assert "Unduh HiFi" in id_action_text, f"Unexpected ID text: {id_action_text}"
    assert page.locator('text=Studi Kasus Rekayasa & Solusi Teknis').is_visible()
    assert page.get_by_role("heading", name="Sinkronisasi Lirik Kata-demi-Kata Real-Time").is_visible()
    
    # Check projects catalog page
    page.goto(f'http://localhost:{PORT}/projects/', wait_until='networkidle')
    page.wait_for_timeout(600)
    hifi_card = page.locator('a[href="/projects/hifi"]')
    assert hifi_card.is_visible()
    card_status = hifi_card.locator('[data-project-status]').inner_text()
    # In Indonesian, it should be Tersedia or Available
    assert card_status in ['Tersedia', 'Available'], f"Unexpected card status: {card_status}"
    
    # Screenshot for check
    Path('checks').mkdir(exist_ok=True)
    page.goto(f'http://localhost:{PORT}/projects/hifi/', wait_until='networkidle')
    page.screenshot(path='checks/hifi-released-en.png', full_page=True)
    page.locator('button[data-language="id"]').click()
    page.wait_for_timeout(500)
    page.screenshot(path='checks/hifi-released-id.png', full_page=True)
    
    assert len(errors) == 0, f"Errors found: {errors}"
    print("ALL HIFI RELEASE CHECKS PASSED SUCCESSFULLY!")

httpd.shutdown()
