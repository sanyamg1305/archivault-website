import os
import re

ROOT_DIR = "/Users/sanyamgolechha/Documents/Sanyam/ARCHIVAULT/Codes/Website/archivault-website"

FONTS_MATCH = 'href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&amp;display=swap"'
FONTS_REPLACE = 'href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=Space+Mono:ital,wght@0,400;0,700;1,400;1,700&amp;display=swap"'

INJECTED_ASSETS_LIGHT_MONO = """
<!-- FUTURISTIC INTERACTIVE OVERLAYS & CONTROLS -->
<div id="scroll-progress" style="position: fixed; top: 0; left: 0; height: 3px; background: var(--blue); z-index: 10001; width: 0%; transition: width 0.1s ease; box-shadow: 0 0 8px var(--blue-glow);"></div>
<div class="scan-line" style="position: fixed; top: 0; left: 0; width: 100%; height: 4px; background: linear-gradient(to right, transparent, var(--blue), transparent); opacity: 0.03; z-index: 10000; pointer-events: none; animation: scan 8s linear infinite;"></div>

<style>
@keyframes scan {
  0% { top: 0%; }
  50% { top: 100%; }
  100% { top: 0%; }
}
/* Mouse spotlight/shine support for light mode */
.card, .pricing-card, .c-card, .blog-card, .contact-card, .feature-block, .result-card, .testimonial-card, .cta-block, .os-preview {
  position: relative !important;
  overflow: hidden !important;
}
.card::before, .pricing-card::before, .c-card::before, .blog-card::before, .contact-card::before, .feature-block::before, .result-card::before, .testimonial-card::before, .cta-block::before, .os-preview::before {
  content: ''; position: absolute; top: 0; left: 0; right: 0; bottom: 0;
  background: radial-gradient(300px circle at var(--mouse-x, 0) var(--mouse-y, 0), rgba(47, 91, 255, 0.06), transparent 80%);
  opacity: 0; transition: opacity 0.3s; pointer-events: none; z-index: 1;
}
.card:hover::before, .pricing-card:hover::before, .c-card:hover::before, .blog-card:hover::before, .contact-card:hover::before, .feature-block:hover::before, .result-card:hover::before, .testimonial-card:hover::before, .cta-block:hover::before, .os-preview:hover::before {
  opacity: 1;
}
.card > *, .pricing-card > *, .c-card > *, .blog-card > *, .contact-card > *, .feature-block > *, .result-card > *, .testimonial-card > *, .cta-block > *, .os-preview > * {
  position: relative;
  z-index: 2;
}
/* Futuristic card hover enhancements */
.card:hover, .pricing-card:hover, .c-card:hover, .blog-card:hover, .contact-card:hover, .feature-block:hover, .result-card:hover, .os-preview:hover {
  transform: translateY(-4px);
  border-color: rgba(47, 91, 255, 0.25) !important;
  box-shadow: 0 12px 30px rgba(47, 91, 255, 0.05) !important;
}
.nav-cta, .btn-primary, .book-btn {
  box-shadow: 0 4px 14px rgba(47, 91, 255, 0.18);
  transition: all 0.25s ease !important;
}
.nav-cta:hover, .btn-primary:hover, .book-btn:hover {
  box-shadow: 0 6px 20px rgba(47, 91, 255, 0.35) !important;
  transform: translateY(-1px) scale(1.02);
}

/* Futuristic Monospaced typography overrides */
.hero-kicker, .section-kicker, .kicker, .tag, .pricing-badge, .os-title, .os-tab, .os-status-badge, .fc-label, .meta, .hero-stat .lbl, .pricing-freq {
  font-family: 'Space Mono', Courier, monospace !important;
  text-transform: uppercase;
  font-size: 11px !important;
  letter-spacing: 0.12em !important;
}
.hero-stat .lbl { text-transform: none; font-size: 12px !important; letter-spacing: 0.02em !important; }
</style>

<script>
// Mouse Move Spotlight Interaction
document.addEventListener('mousemove', e => {
  document.querySelectorAll('.card, .pricing-card, .c-card, .blog-card, .contact-card, .feature-block, .result-card, .testimonial-card, .cta-block, .os-preview').forEach(item => {
    const rect = item.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    item.style.setProperty('--mouse-x', `${x}px`);
    item.style.setProperty('--mouse-y', `${y}px`);
  });
});

// Scroll Progress Bar
window.addEventListener('scroll', () => {
  const scrollable = document.documentElement.scrollHeight - window.innerHeight;
  const scrolled = window.scrollY;
  const progressWidth = scrollable > 0 ? (scrolled / scrollable) * 100 : 0;
  const progressEl = document.getElementById('scroll-progress');
  if (progressEl) progressEl.style.width = progressWidth + '%';
});
</script>
"""

def process_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Inject Space Mono font link if not present
    content_new = content
    if 'Space+Mono' not in content_new:
        content_new = content_new.replace(FONTS_MATCH, FONTS_REPLACE)
        # Fallback just in case spacing is different
        content_new = re.sub(r'href="https://fonts.googleapis.com/css2\?family=DM\+Serif\+Display:ital@0;1(&amp;)?display=swap"', FONTS_REPLACE, content_new)

    # 2. Re-inject the updated light assets block containing monospaced classes
    if 'FUTURISTIC INTERACTIVE OVERLAYS' in content_new:
        # Strip old injected overlays first
        content_new = re.sub(r'<!-- FUTURISTIC INTERACTIVE OVERLAYS & CONTROLS -->.*?</script>', '', content_new, flags=re.DOTALL)
        
    # Re-inject at the end of body
    if '</body>' in content_new:
        content_new = content_new.replace('</body>', INJECTED_ASSETS_LIGHT_MONO + '\n</body>')

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content_new)
    print(f"Processed futuristic monospaced text variables for: {os.path.basename(filepath)}")

def main():
    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for file in files:
            if file.endswith('.html'):
                process_file(os.path.join(root, file))

if __name__ == '__main__':
    main()
