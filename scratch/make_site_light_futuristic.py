import os
import re

ROOT_DIR = "/Users/sanyamgolechha/Documents/Sanyam/ARCHIVAULT/Codes/Website/archivault-website"

# Futuristic light variables replacement
LIGHT_VARIABLES = """
  --ink: #0F0F10;
  --ink2: #1E2D45;
  --muted: #6B7A96;
  --dim: #D8DEE9;
  --bg: #FAFAF8;
  --white: #FFFFFF;
  --blue: #2F5BFF;
  --blue-d: #1E4AE6;
  --blue-l: #ECF0FF;
  --green: #15803D;
  --green-l: #F0FDF4;
  --red: #D93636;
  --red-l: #FEF2F2;
  --amber: #B45309;
  --amber-l: #FFFBEB;
  --serif: 'DM Serif Display', Georgia, serif;
  --sans: 'Google Sans', 'Google Sans Variable', system-ui, sans-serif;
  --blue-glow: rgba(47, 91, 255, 0.25);
"""

INJECTED_ASSETS_LIGHT = """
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
.card, .pricing-card, .c-card, .blog-card, .contact-card, .feature-block, .result-card, .testimonial-card, .cta-block {
  position: relative !important;
  overflow: hidden !important;
}
.card::before, .pricing-card::before, .c-card::before, .blog-card::before, .contact-card::before, .feature-block::before, .result-card::before, .testimonial-card::before, .cta-block::before {
  content: ''; position: absolute; top: 0; left: 0; right: 0; bottom: 0;
  background: radial-gradient(300px circle at var(--mouse-x, 0) var(--mouse-y, 0), rgba(47, 91, 255, 0.06), transparent 80%);
  opacity: 0; transition: opacity 0.3s; pointer-events: none; z-index: 1;
}
.card:hover::before, .pricing-card:hover::before, .c-card:hover::before, .blog-card:hover::before, .contact-card:hover::before, .feature-block:hover::before, .result-card:hover::before, .testimonial-card:hover::before, .cta-block:hover::before {
  opacity: 1;
}
.card > *, .pricing-card > *, .c-card > *, .blog-card > *, .contact-card > *, .feature-block > *, .result-card > *, .testimonial-card > *, .cta-block > * {
  position: relative;
  z-index: 2;
}
/* Subtle cards shadows & hover enhancements */
.card:hover, .pricing-card:hover, .c-card:hover, .blog-card:hover, .contact-card:hover, .feature-block:hover, .result-card:hover {
  transform: translateY(-4px);
  border-color: rgba(47, 91, 255, 0.25) !important;
  box-shadow: 0 12px 30px rgba(47, 91, 255, 0.05) !important;
}
.nav-cta, .btn-primary, .book-btn {
  box-shadow: 0 4px 14px rgba(47, 91, 255, 0.2);
  transition: all 0.25s ease !important;
}
.nav-cta:hover, .btn-primary:hover, .book-btn:hover {
  box-shadow: 0 6px 20px rgba(47, 91, 255, 0.4) !important;
  transform: translateY(-1px) scale(1.02);
}
</style>

<script>
// Mouse Move Spotlight Interaction
document.addEventListener('mousemove', e => {
  document.querySelectorAll('.card, .pricing-card, .c-card, .blog-card, .contact-card, .feature-block, .result-card, .testimonial-card, .cta-block').forEach(item => {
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
    # Skip if manual.html, as we will write a clean light manual version separately
    if os.path.basename(filepath) == 'manual.html':
        return
        
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Clean up previously injected assets block
    content_clean = content
    if 'FUTURISTIC INTERACTIVE OVERLAYS' in content_clean:
        # Locate block and remove it to avoid duplicates
        pattern = r'<!-- FUTURISTIC INTERACTIVE OVERLAYS & CONTROLS -->.*?<!-- Scroll Progress Bar -->\s*</script>'
        content_clean = re.sub(r'<!-- FUTURISTIC INTERACTIVE OVERLAYS & CONTROLS -->.*?</script>', '', content_clean, flags=re.DOTALL)

    # 2. Replace variables in :root
    content_new, count = re.subn(r'(:root\s*\{)(.*?)(\})', r'\1' + LIGHT_VARIABLES + r'\3', content_clean, flags=re.DOTALL)
    
    # 3. Restore navigation scrolled background to transparent / light grey
    content_new, rgba_count = re.subn(r'rgba\(\s*10\s*,\s*10\s*,\s*12\s*,\s*([0-9.]+)\)', r'rgba(250, 250, 248, \1)', content_new)

    # 4. Restore c-card.good background back to #fff
    if 'c-card.good' in content_new:
        content_new = content_new.replace('var(--white) 80%', '#fff 80%')

    # 5. Inject light version assets block before </body>
    if 'FUTURISTIC INTERACTIVE OVERLAYS' not in content_new:
        if '</body>' in content_new:
            content_new = content_new.replace('</body>', INJECTED_ASSETS_LIGHT + '\n</body>')

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content_new)
    print(f"Processed light theme updates for: {os.path.basename(filepath)}")

def main():
    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if not d.startswith('.')]
        for file in files:
            if file.endswith('.html'):
                process_file(os.path.join(root, file))

if __name__ == '__main__':
    main()
