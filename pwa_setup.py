"""
PWA Setup Script for Streamlit Resume Analyzer
Patches Streamlit's index.html to inject PWA manifest, service worker registration,
and meta tags. Also copies PWA assets into Streamlit's static directory.
"""

import os
import sys
import shutil
import streamlit as st

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

def get_streamlit_static_dir():
    """Get the path to Streamlit's static files directory."""
    streamlit_dir = os.path.dirname(st.__file__)
    return os.path.join(streamlit_dir, "static")

def setup_pwa():
    """Inject PWA files and patch Streamlit's index.html."""
    static_dir = get_streamlit_static_dir()
    index_path = os.path.join(static_dir, "index.html")
    project_dir = os.path.dirname(os.path.abspath(__file__))

    # --- 1. Copy icons ---
    icons_dest = os.path.join(static_dir, "icons")
    icons_src = os.path.join(project_dir, "static", "icons")
    if os.path.exists(icons_src):
        os.makedirs(icons_dest, exist_ok=True)
        for icon_file in os.listdir(icons_src):
            src = os.path.join(icons_src, icon_file)
            dst = os.path.join(icons_dest, icon_file)
            shutil.copy2(src, dst)
        print(f"  [OK] Icons copied to {icons_dest}")

    # --- 2. Copy manifest.json ---
    manifest_src = os.path.join(project_dir, "manifest.json")
    manifest_dest = os.path.join(static_dir, "manifest.json")
    if os.path.exists(manifest_src):
        shutil.copy2(manifest_src, manifest_dest)
        print(f"  [OK] manifest.json copied to {manifest_dest}")

    # --- 3. Copy service-worker.js ---
    sw_src = os.path.join(project_dir, "service-worker.js")
    sw_dest = os.path.join(static_dir, "service-worker.js")
    if os.path.exists(sw_src):
        shutil.copy2(sw_src, sw_dest)
        print(f"  [OK] service-worker.js copied to {sw_dest}")

    # --- 4. Copy offline.html ---
    offline_src = os.path.join(project_dir, "static", "offline.html")
    offline_dest = os.path.join(static_dir, "offline.html")
    if os.path.exists(offline_src):
        shutil.copy2(offline_src, offline_dest)
        print(f"  [OK] offline.html copied to {offline_dest}")

    # --- 5. Patch index.html ---
    if not os.path.exists(index_path):
        print(f"  [WARN] index.html not found at {index_path}")
        return

    with open(index_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Check if already patched
    if "<!-- PWA_PATCHED -->" in content:
        print("  [INFO] index.html already patched for PWA. Skipping.")
        return

    pwa_head_injection = """
    <!-- PWA_PATCHED -->
    <link rel="manifest" href="/manifest.json">
    <meta name="theme-color" content="#0A73B7">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="apple-mobile-web-app-title" content="Resume Analyzer">
    <link rel="apple-touch-icon" href="/static/icons/icon-192.png">
    <meta name="description" content="AI-powered resume analyzer that matches resumes to job descriptions.">
    """

    pwa_sw_script = """
    <script>
      if ('serviceWorker' in navigator) {
        window.addEventListener('load', () => {
          navigator.serviceWorker.register('/service-worker.js')
            .then(reg => console.log('[PWA] Service Worker registered:', reg.scope))
            .catch(err => console.log('[PWA] SW registration failed:', err));
        });
      }
    </script>
    """

    # Inject into <head>
    content = content.replace("</head>", pwa_head_injection + "\n  </head>", 1)

    # Inject before </body>
    content = content.replace("</body>", pwa_sw_script + "\n  </body>", 1)

    with open(index_path, "w", encoding="utf-8") as f:
        f.write(content)

    print("  [OK] index.html patched with PWA meta tags and service worker registration.")


if __name__ == "__main__":
    print("\n[PWA] Setting up PWA for Resume Analyzer...\n")
    setup_pwa()
    print("\n[PWA] Setup complete!\n")

