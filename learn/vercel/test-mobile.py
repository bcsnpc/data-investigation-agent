import json,subprocess,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2];out=root/'.local/learn/screens';(out/'mobile').mkdir(parents=True,exist_ok=True);(out/'vercel').mkdir(parents=True,exist_ok=True)
# Local ephemeral TLS certificate; never uploaded or committed.
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import rsa
import datetime
tls=root/'.local/learn/tls';tls.mkdir(parents=True,exist_ok=True)
key=rsa.generate_private_key(public_exponent=65537,key_size=2048);name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'localhost')]);now=datetime.datetime.now(datetime.timezone.utc)
cert=x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(now-datetime.timedelta(days=1)).not_valid_after(now+datetime.timedelta(days=2)).add_extension(x509.SubjectAlternativeName([x509.DNSName('localhost')]),False).sign(key,hashes.SHA256())
(tls/'key.pem').write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()));(tls/'cert.pem').write_bytes(cert.public_bytes(serialization.Encoding.PEM))
p=subprocess.Popen(['node','test-server.mjs'],cwd=root/'learn/vercel',stdout=subprocess.PIPE,text=True)
try:
 credential=json.loads(p.stdout.readline())
 with sync_playwright() as pw:
  browser=pw.chromium.launch(**({'channel':'msedge'} if sys.platform=='win32' else {}),headless=True)
  context=browser.new_context(ignore_https_errors=True);page=context.new_page()
  page.goto('https://localhost:8769/login');page.set_viewport_size({'width':375,'height':812});page.screenshot(path=str(out/'vercel/login.png'))
  page.get_by_label('Username').fill('test');page.get_by_label('Password').fill(credential['password']);page.get_by_role('button',name='Sign in',exact=True).click();page.wait_for_selector('#content h1')
  for w,h in [(375,812),(414,896),(1366,768)]:
   page.set_viewport_size({'width':w,'height':h});page.evaluate("show('01_01')")
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
   if w<900:
    page.locator('#menu').click();assert page.locator('#nav').is_visible();page.locator('#nav [data-unit="01_02"]').click();assert not page.locator('#nav').is_visible();page.locator('.mobile-outline summary').click()
   page.locator('#content h2').first.scroll_into_view_if_needed();page.screenshot(path=str(out/'mobile'/f'unit-{w}.png'))
   page.evaluate("show('01_01')");page.locator('details.technical > summary').click();page.locator('.source').scroll_into_view_if_needed();page.screenshot(path=str(out/'mobile'/f'code-{w}.png'))
   page.evaluate('quiz(1)');page.locator('input[name=q0]').first.check();page.locator('[data-answer="0"]').click();assert page.locator('#feedback-0').inner_text();page.screenshot(path=str(out/'vercel'/f'authenticated-{w}.png'))
  page.locator('#deployment').click();assert 'Which version should I follow?' in page.locator('#content').inner_text();page.screenshot(path=str(out/'vercel/where-dia-runs.png'));page.locator('details.technical > summary').click();assert page.locator('#content').inner_text().find('inspector-b5cb9e41')>=0;page.screenshot(path=str(out/'vercel/azure-deployment.png'));assert context.cookies()[0]['httpOnly'] and context.cookies()[0]['secure']
  page.goto('https://localhost:8769/logout');page.get_by_role('button',name='Sign out').click();assert page.url.endswith('/login')
  browser.close()
 print('PASS mobile widths, navigation, code, quizzes, login, secure cookie, logout')
finally:p.terminate();p.wait()
