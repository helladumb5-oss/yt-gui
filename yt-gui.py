import http.server
import socketserver
import json
import subprocess
import threading
import os
import sys
import re
import glob
import shutil
import mimetypes
import urllib.request

APP_VERSION = "1.1.3"
GITHUB_RAW_URL = "https://raw.githubusercontent.com/helladumb5-oss/yt-gui/main/yt-gui.py"
PORT = 8420
TMP_DIR = os.path.expanduser("~/Documents/.ytgui_tmp")
os.makedirs(TMP_DIR, exist_ok=True)


def get_ytdlp_version():
    try:
        res = subprocess.run(
            ["yt-dlp", "--version"], capture_output=True, text=True, timeout=5
        )
        return res.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


YTDLP_VERSION = get_ytdlp_version()

state = {
    "status": "idle",
    "progress": 0,
    "log": "",
    "file": "",
    "filename": "",
    "ytdlp_version": YTDLP_VERSION,
    "ytdlp_update_log": "",
    "ytdlp_update_ok": False,
    "updating_ytdlp": False,
    "gui_update_log": "",
    "gui_update_ok": False,
    "updating_gui": False,
}

active_proc = None
proc_lock = threading.Lock()
cancel_requested = False

HTML_UI = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
<title>yt-gui</title>
<style>
  :root {{
    --bg: #F2F2F7;
    --card: #FFFFFF;
    --text: #000000;
    --secondary: #8E8E93;
    --accent: #007AFF;
    --danger: #FF3B30;
    --success: #34C759;
    --border: rgba(60, 60, 67, 0.12);
    --segment-bg: rgba(118, 118, 128, 0.12);
    --segment-active: #FFFFFF;
    --switch-off: #E9E9EA;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{
      --bg: #000000;
      --card: #1C1C1E;
      --text: #FFFFFF;
      --secondary: #8E8E93;
      --accent: #0A84FF;
      --danger: #FF453A;
      --success: #30D158;
      --border: rgba(84, 84, 88, 0.45);
      --segment-bg: rgba(118, 118, 128, 0.24);
      --segment-active: #636366;
      --switch-off: #39393D;
    }}
  }}
  * {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
  body {{
    margin: 0;
    padding: env(safe-area-inset-top, 20px) 16px env(safe-area-inset-bottom, 20px);
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", sans-serif;
    background: var(--bg);
    color: var(--text);
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
  .container {{ width: 100%; max-width: 440px; }}
  .header-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 16px 4px 20px;
  }}
  h1 {{
    font-size: 32px;
    font-weight: 700;
    letter-spacing: -0.5px;
    margin: 0;
  }}
  .icon-btn {{
    background: var(--card);
    border: none;
    color: var(--text);
    width: 38px;
    height: 38px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
  }}
  .icon-btn:active {{ opacity: 0.7; }}
  .icon-btn svg {{
    width: 20px;
    height: 20px;
    stroke: currentColor;
    stroke-width: 2;
    stroke-linecap: round;
    stroke-linejoin: round;
    fill: none;
  }}
  .card {{
    background: var(--card);
    border-radius: 14px;
    overflow: hidden;
    margin-bottom: 18px;
  }}
  .input-row {{
    display: flex;
    align-items: center;
    padding: 12px 12px 12px 16px;
    border-bottom: 0.5px solid var(--border);
    gap: 8px;
  }}
  input[type="url"] {{
    flex: 1;
    min-width: 0;
    border: none;
    background: transparent;
    color: var(--text);
    font-size: 16px;
    outline: none;
    padding: 2px 0;
  }}
  .clear-btn {{
    display: none;
    background: var(--segment-bg);
    color: var(--secondary);
    border: none;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    flex-shrink: 0;
    padding: 0;
  }}
  .clear-btn svg {{
    width: 12px;
    height: 12px;
    stroke: currentColor;
    stroke-width: 2.5;
    stroke-linecap: round;
  }}
  .segmented {{
    display: flex;
    background: var(--segment-bg);
    border-radius: 9px;
    padding: 2px;
    margin: 12px 16px;
  }}
  .segmented button {{
    flex: 1;
    border: none;
    background: transparent;
    color: var(--text);
    font-size: 14px;
    font-weight: 500;
    padding: 7px 0;
    border-radius: 7px;
    transition: background 0.2s, box-shadow 0.2s;
  }}
  .segmented button.active {{
    background: var(--segment-active);
    font-weight: 600;
    box-shadow: 0 2px 6px rgba(0,0,0,0.08);
  }}
  .row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 13px 16px;
    border-top: 0.5px solid var(--border);
    font-size: 16px;
  }}
  .row.no-border {{ border-top: none; }}
  .update-row {{
    display: flex;
    flex-direction: column;
    padding: 4px 16px;
    border-top: 0.5px solid var(--border);
  }}
  .update-row.no-border {{ border-top: none; }}
  select {{
    background: transparent;
    border: none;
    color: var(--secondary);
    font-size: 16px;
    direction: rtl;
    outline: none;
  }}
  .primary-btn, .secondary-btn, .danger-btn {{
    width: 100%;
    border: none;
    border-radius: 14px;
    padding: 15px;
    font-size: 17px;
    font-weight: 600;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
  }}
  .primary-btn {{ background: var(--accent); color: #FFF; }}
  .secondary-btn {{ background: var(--segment-bg); color: var(--text); margin-top: 12px; padding: 12px; font-size: 15px; }}
  .danger-btn {{ background: rgba(255, 59, 48, 0.14); color: var(--danger); margin-top: 12px; padding: 12px; font-size: 15px; }}
  .link-btn {{
    width: 100%;
    background: transparent;
    border: none;
    color: var(--accent);
    font-size: 16px;
    font-weight: 500;
    text-align: left;
    padding: 10px 0;
    cursor: pointer;
  }}
  .primary-btn svg, .secondary-btn svg {{
    width: 19px;
    height: 19px;
    stroke: currentColor;
    stroke-width: 2.3;
    stroke-linecap: round;
    stroke-linejoin: round;
    fill: none;
  }}
  button:active {{ opacity: 0.72; }}
  button:disabled {{ opacity: 0.45; }}
  .status-card {{ padding: 16px; display: none; margin-top: 18px; }}
  .status-header {{
    display: flex;
    justify-content: space-between;
    font-size: 14px;
    font-weight: 600;
    margin-bottom: 10px;
  }}
  .progress-track {{
    width: 100%;
    height: 5px;
    background: var(--segment-bg);
    border-radius: 3px;
    overflow: hidden;
  }}
  .progress-fill {{
    height: 100%;
    width: 0%;
    background: var(--accent);
    transition: width 0.3s ease;
  }}
  .log {{
    margin-top: 10px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12px;
    color: var(--secondary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .switch {{
    position: relative;
    display: inline-block;
    width: 50px;
    height: 30px;
    flex-shrink: 0;
  }}
  .switch input {{ opacity: 0; width: 0; height: 0; }}
  .slider {{
    position: absolute;
    cursor: pointer;
    top: 0; left: 0; right: 0; bottom: 0;
    background-color: var(--switch-off);
    transition: 0.25s;
    border-radius: 30px;
  }}
  .slider:before {{
    position: absolute;
    content: "";
    height: 24px;
    width: 24px;
    left: 3px;
    bottom: 3px;
    background-color: white;
    transition: 0.25s;
    border-radius: 50%;
    box-shadow: 0 2px 4px rgba(0,0,0,0.2);
  }}
  input:checked + .slider {{ background-color: var(--success); }}
  input:checked + .slider:before {{ transform: translateX(20px); }}
  .modal-backdrop {{
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.45);
    display: none;
    align-items: flex-end;
    justify-content: center;
    z-index: 50;
  }}
  .modal-backdrop.open {{ display: flex; }}
  .modal-sheet {{
    width: 100%;
    max-width: 440px;
    background: var(--bg);
    border-radius: 20px 20px 0 0;
    padding: 18px 16px calc(env(safe-area-inset-bottom, 20px) + 12px);
    max-height: 85vh;
    overflow-y: auto;
  }}
  .modal-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 14px;
    padding: 0 4px;
  }}
  .modal-header h2 {{ font-size: 20px; font-weight: 700; margin: 0; }}
  .done-btn {{
    background: none;
    border: none;
    color: var(--accent);
    font-size: 17px;
    font-weight: 600;
    cursor: pointer;
    padding: 4px;
  }}
  .update-box {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12px;
    color: var(--secondary);
    padding: 0 0 12px;
    white-space: pre-wrap;
    word-break: break-word;
    display: none;
    max-height: 110px;
    overflow-y: auto;
    align-items: center;
    gap: 6px;
  }}
  .update-box.ok {{
    display: flex;
    color: var(--success);
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Helvetica Neue", sans-serif;
    font-size: 13px;
    font-weight: 500;
  }}
  .update-box svg {{
    width: 16px;
    height: 16px;
    stroke: var(--success);
    stroke-width: 2.8;
    stroke-linecap: round;
    stroke-linejoin: round;
    fill: none;
    flex-shrink: 0;
  }}
  .shortcut-guide {{
    display: none;
    padding: 0 0 12px;
    font-size: 13px;
    color: var(--secondary);
    line-height: 1.45;
  }}
  .shortcut-header {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
  }}
  .shortcut-icon {{
    width: 48px;
    height: 48px;
    background: #1C1C1E;
    border-radius: 11px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    font-size: 13px;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", sans-serif;
    box-shadow: 0 2px 4px rgba(0,0,0,0.15);
    flex-shrink: 0;
  }}
  .shortcut-icon .prompt {{
    color: #FFFFFF;
    font-family: Menlo, ui-monospace, monospace;
    margin-right: 1px;
  }}
  .shortcut-icon .text-gui {{
    color: #FF2D55;
    font-style: italic;
    font-weight: 800;
    font-size: 14px;
    letter-spacing: -0.5px;
  }}
  .shortcut-guide ol {{
    margin: 6px 0 12px;
    padding-left: 18px;
  }}
  .shortcut-actions {{
    display: flex;
    gap: 8px;
  }}
  .shortcut-actions button {{
    flex: 1;
    border: none;
    border-radius: 10px;
    padding: 10px;
    font-size: 13px;
    font-weight: 600;
    text-align: center;
    cursor: pointer;
  }}
  .shortcut-actions .copy-cmd-btn {{
    background: var(--segment-bg);
    color: var(--text);
  }}
  .shortcut-actions .open-sc-btn {{
    background: var(--accent);
    color: #FFF;
  }}
  .version-footer {{
    text-align: center;
    font-size: 12px;
    color: var(--secondary);
    margin-top: 4px;
    padding-bottom: 4px;
  }}
</style>
</head>
<body>
<div class="container">
  <div class="header-row">
    <h1>yt-dlp</h1>
    <button class="icon-btn" onclick="openSettings()" aria-label="Settings">
      <svg viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="3"></circle>
        <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"></path>
      </svg>
    </button>
  </div>

  <div class="card">
    <div class="input-row">
      <input type="url" id="url" placeholder="Paste video URL..." autocomplete="off" oninput="toggleClear()" onfocus="autoFillClipboard()">
      <button class="clear-btn" id="clear-btn" onclick="clearUrl()" aria-label="Clear URL">
        <svg viewBox="0 0 24 24">
          <line x1="18" y1="6" x2="6" y2="18"></line>
          <line x1="6" y1="6" x2="18" y2="18"></line>
        </svg>
      </button>
    </div>
    <div class="segmented">
      <button id="mode-video" class="active" onclick="setMode('video')">Video</button>
      <button id="mode-audio" onclick="setMode('audio')">Audio</button>
    </div>
    <div class="row" id="quality-row">
      <span>Quality</span>
      <select id="quality" onchange="savePrefs()">
        <option value="best">Best (MP4)</option>
        <option value="1080">1080p</option>
        <option value="720">720p</option>
      </select>
    </div>
    <div class="row" id="audio-fmt-row" style="display: none;">
      <span>Audio Format</span>
      <select id="audio-fmt" onchange="savePrefs()">
        <option value="aac">AAC</option>
        <option value="m4a">M4A</option>
      </select>
    </div>
  </div>

  <button class="primary-btn" id="dl-btn" onclick="startDownload()">
    <svg viewBox="0 0 24 24">
      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
      <polyline points="7 10 12 15 17 10"></polyline>
      <line x1="12" y1="15" x2="12" y2="3"></line>
    </svg>
    <span>Download</span>
  </button>

  <div class="card status-card" id="status-card">
    <div class="status-header">
      <span id="status-text">Downloading...</span>
      <span id="status-pct">0%</span>
    </div>
    <div class="progress-track">
      <div class="progress-fill" id="progress-fill"></div>
    </div>
    <div class="log" id="status-log">Starting yt-dlp...</div>
    <button class="danger-btn" id="cancel-btn" onclick="cancelDownload()" style="display: none;">Cancel Download</button>
    <button class="secondary-btn" id="share-btn" onclick="triggerShare()" style="display: none;">
      <svg viewBox="0 0 24 24">
        <path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"></path>
        <polyline points="16 6 12 2 8 6"></polyline>
        <line x1="12" y1="2" x2="12" y2="15"></line>
      </svg>
      <span>Share</span>
    </button>
  </div>
</div>

<!-- Settings Sheet -->
<div class="modal-backdrop" id="settings-modal" onclick="backdropClose(event)">
  <div class="modal-sheet">
    <div class="modal-header">
      <h2>Settings</h2>
      <button class="done-btn" onclick="closeSettings()">Done</button>
    </div>
    <div class="card">
      <div class="row no-border">
        <span>Embed Metadata</span>
        <label class="switch">
          <input type="checkbox" id="opt-metadata" onchange="savePrefs()">
          <span class="slider"></span>
        </label>
      </div>
      <div class="row">
        <span>Trim Titles</span>
        <label class="switch">
          <input type="checkbox" id="opt-trim" onchange="savePrefs()">
          <span class="slider"></span>
        </label>
      </div>
    </div>
    <div class="card">
      <div class="update-row no-border">
        <button class="link-btn" onclick="toggleShortcutGuide()">Add Shortcut to Home Screen</button>
        <div class="shortcut-guide" id="shortcut-guide">
          <div class="shortcut-header">
            <div class="shortcut-icon">
              <span class="prompt">&gt;_</span><span class="text-gui">gui</span>
            </div>
            <div>
              <strong style="color: var(--text);">Create Home Screen Shortcut</strong><br>
              <span style="font-size: 12px; color: var(--secondary);">Using iOS Shortcuts app</span>
            </div>
          </div>
          <ol>
            <li>Open <strong>Shortcuts</strong> and tap <strong>+</strong>.</li>
            <li>Add <strong>a-Shell mini → Execute Command</strong>.</li>
            <li>Paste <code>yt-gui</code> as the command.</li>
            <li>Tap the shortcut title → <strong>Add to Home Screen</strong>.</li>
          </ol>
          <div class="shortcut-actions">
            <button class="copy-cmd-btn" id="copy-cmd-btn" onclick="copyShortcutCmd()">Copy Command</button>
            <button class="open-sc-btn" onclick="openShortcutsApp()">Open Shortcuts</button>
          </div>
        </div>
      </div>
    </div>
    <div class="card">
      <div class="update-row no-border">
        <button class="link-btn" id="update-ytdlp-btn" onclick="checkYtdlpUpdates()">Check for yt-dlp Updates</button>
        <div class="update-box" id="update-ytdlp-box"></div>
      </div>
      <div class="update-row">
        <button class="link-btn" id="update-gui-btn" onclick="checkGuiUpdates()">Check for yt-gui Updates</button>
        <div class="update-box" id="update-gui-box"></div>
      </div>
    </div>
    <div class="version-footer" id="version-footer">yt-gui v{APP_VERSION} · yt-dlp {YTDLP_VERSION}</div>
  </div>
</div>

<script>
  let mode = 'video';
  let pollTimer = null;
  let ytdlpUpdateTimer = null;
  let guiUpdateTimer = null;
  let lastFilename = '';
  const APP_VERSION = '{APP_VERSION}';

  function loadPrefs() {{
    mode = localStorage.getItem('ytgui_mode') || 'video';
    document.getElementById('quality').value = localStorage.getItem('ytgui_quality') || 'best';
    document.getElementById('audio-fmt').value = localStorage.getItem('ytgui_audio_fmt') || 'aac';
    document.getElementById('opt-metadata').checked = localStorage.getItem('ytgui_meta') === 'true';
    document.getElementById('opt-trim').checked = localStorage.getItem('ytgui_trim') === 'true';
    applyModeUI();
  }}

  function savePrefs() {{
    localStorage.setItem('ytgui_mode', mode);
    localStorage.setItem('ytgui_quality', document.getElementById('quality').value);
    localStorage.setItem('ytgui_audio_fmt', document.getElementById('audio-fmt').value);
    localStorage.setItem('ytgui_meta', document.getElementById('opt-metadata').checked);
    localStorage.setItem('ytgui_trim', document.getElementById('opt-trim').checked);
  }}

  function applyModeUI() {{
    document.getElementById('mode-video').classList.toggle('active', mode === 'video');
    document.getElementById('mode-audio').classList.toggle('active', mode === 'audio');
    document.getElementById('quality-row').style.display = mode === 'video' ? 'flex' : 'none';
    document.getElementById('audio-fmt-row').style.display = mode === 'audio' ? 'flex' : 'none';
  }}

  function setMode(m) {{
    mode = m;
    applyModeUI();
    savePrefs();
  }}

  function toggleClear() {{
    const val = document.getElementById('url').value;
    document.getElementById('clear-btn').style.display = val.length > 0 ? 'flex' : 'none';
  }}

  function clearUrl() {{
    const inp = document.getElementById('url');
    inp.value = '';
    toggleClear();
    inp.focus();
  }}

  async function autoFillClipboard() {{
    const inp = document.getElementById('url');
    if (inp.value.trim().length > 0) return;
    try {{
      const res = await fetch('/clipboard');
      const data = await res.json();
      if (data.url && /^https?:\/\//i.test(data.url.trim())) {{
        inp.value = data.url.trim();
        toggleClear();
      }}
    }} catch (e) {{}}
  }}

  function openSettings() {{ document.getElementById('settings-modal').classList.add('open'); }}
  function closeSettings() {{ document.getElementById('settings-modal').classList.remove('open'); }}
  function backdropClose(e) {{ if (e.target.id === 'settings-modal') closeSettings(); }}

  function toggleShortcutGuide() {{
    const el = document.getElementById('shortcut-guide');
    el.style.display = el.style.display === 'block' ? 'none' : 'block';
  }}

  async function copyShortcutCmd() {{
    const btn = document.getElementById('copy-cmd-btn');
    try {{
      if (navigator.clipboard) {{
        await navigator.clipboard.writeText('yt-gui');
      }} else {{
        await fetch('/copy-command', {{ method: 'POST' }});
      }}
      btn.innerText = 'Copied!';
      setTimeout(() => {{ btn.innerText = 'Copy Command'; }}, 1500);
    }} catch (e) {{
      btn.innerText = 'Failed';
    }}
  }}

  async function openShortcutsApp() {{
    try {{
      await fetch('/open-shortcuts', {{ method: 'POST' }});
    }} catch (e) {{}}
  }}

  const CHECK_SVG = '<svg viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"></polyline></svg>';

  function renderUpdateBox(box, text, isOk) {{
    if (isOk) {{
      box.classList.add('ok');
      box.innerHTML = CHECK_SVG + '<span></span>';
      box.querySelector('span').innerText = text;
    }} else {{
      box.classList.remove('ok');
      box.innerText = text;
    }}
  }}

  async function checkYtdlpUpdates() {{
    const btn = document.getElementById('update-ytdlp-btn');
    const box = document.getElementById('update-ytdlp-box');
    btn.disabled = true;
    btn.innerText = 'Checking yt-dlp...';
    box.classList.remove('ok');
    box.style.display = 'block';
    box.innerText = 'Comparing installed yt-dlp with PyPI...';

    await fetch('/update-ytdlp', {{ method: 'POST' }});
    if (ytdlpUpdateTimer) clearInterval(ytdlpUpdateTimer);
    ytdlpUpdateTimer = setInterval(async () => {{
      const res = await fetch('/status');
      const data = await res.json();
      if (data.ytdlp_version) {{
        document.getElementById('version-footer').innerText = `yt-gui v${{APP_VERSION}} · yt-dlp ${{data.ytdlp_version}}`;
      }}
      if (data.ytdlp_update_log) {{
        renderUpdateBox(box, data.ytdlp_update_log, data.ytdlp_update_ok);
      }}
      if (!data.updating_ytdlp) {{
        btn.disabled = false;
        btn.innerText = 'Check for yt-dlp Updates';
        clearInterval(ytdlpUpdateTimer);
      }}
    }}, 500);
  }}

  async function checkGuiUpdates() {{
    const btn = document.getElementById('update-gui-btn');
    const box = document.getElementById('update-gui-box');
    btn.disabled = true;
    btn.innerText = 'Checking yt-gui...';
    box.classList.remove('ok');
    box.style.display = 'block';
    box.innerText = 'Checking GitHub for latest version...';

    await fetch('/update-gui', {{ method: 'POST' }});
    if (guiUpdateTimer) clearInterval(guiUpdateTimer);
    guiUpdateTimer = setInterval(async () => {{
      const res = await fetch('/status');
      const data = await res.json();
      if (data.gui_update_log) {{
        renderUpdateBox(box, data.gui_update_log, data.gui_update_ok);
      }}
      if (!data.updating_gui) {{
        btn.disabled = false;
        btn.innerText = 'Check for yt-gui Updates';
        clearInterval(guiUpdateTimer);
      }}
    }}, 500);
  }}

  async function startDownload() {{
    const url = document.getElementById('url').value.trim();
    if (!url) return;

    const payload = {{
      url,
      mode,
      quality: document.getElementById('quality').value,
      audioFormat: document.getElementById('audio-fmt').value,
      embedMetadata: document.getElementById('opt-metadata').checked,
      trimTitles: document.getElementById('opt-trim').checked,
    }};

    document.getElementById('dl-btn').disabled = true;
    document.getElementById('status-card').style.display = 'block';
    document.getElementById('cancel-btn').style.display = 'flex';
    document.getElementById('share-btn').style.display = 'none';
    document.getElementById('status-text').innerText = 'Starting...';
    document.getElementById('status-pct').innerText = '0%';
    document.getElementById('progress-fill').style.width = '0%';

    await fetch('/download', {{
      method: 'POST',
      headers: {{'Content-Type': 'application/json'}},
      body: JSON.stringify(payload)
    }});

    if (pollTimer) clearInterval(pollTimer);
    pollTimer = setInterval(checkStatus, 800);
  }}

  async function cancelDownload() {{
    document.getElementById('cancel-btn').disabled = true;
    await fetch('/cancel', {{ method: 'POST' }});
  }}

  async function triggerShare() {{
    const log = document.getElementById('status-log');
    const btn = document.getElementById('share-btn');
    btn.disabled = true;
    try {{
      if (navigator.share) {{
        const resp = await fetch('/file');
        if (resp.ok) {{
          const blob = await resp.blob();
          const name = lastFilename || 'download';
          const file = new File([blob], name, {{ type: blob.type || 'application/octet-stream' }});
          if (!navigator.canShare || navigator.canShare({{ files: [file] }})) {{
            await navigator.share({{ files: [file] }});
            return;
          }}
        }}
      }}
      const res = await fetch('/share', {{ method: 'POST' }});
      const data = await res.json();
      if (!data.ok && data.error) {{
        log.innerText = data.error;
      }}
    }} catch (e) {{
      if (e && e.name !== 'AbortError') {{
        log.innerText = 'Share error: ' + (e.message || e);
      }}
    }} finally {{
      btn.disabled = false;
    }}
  }}

  async function checkStatus() {{
    const res = await fetch('/status');
    const data = await res.json();
    document.getElementById('progress-fill').style.width = data.progress + '%';
    document.getElementById('status-pct').innerText = Math.round(data.progress) + '%';
    document.getElementById('status-log').innerText = data.log || '';
    if (data.filename) lastFilename = data.filename;

    if (data.status === 'downloading') {{
      document.getElementById('status-text').innerText = 'Downloading...';
      document.getElementById('cancel-btn').disabled = false;
    }} else if (data.status === 'done') {{
      document.getElementById('status-text').innerText = 'Ready to share';
      document.getElementById('progress-fill').style.width = '100%';
      document.getElementById('status-pct').innerText = '100%';
      document.getElementById('dl-btn').disabled = false;
      document.getElementById('cancel-btn').style.display = 'none';
      document.getElementById('share-btn').style.display = 'flex';
      clearInterval(pollTimer);
    }} else if (data.status === 'cancelled') {{
      document.getElementById('status-text').innerText = 'Cancelled';
      document.getElementById('dl-btn').disabled = false;
      document.getElementById('cancel-btn').style.display = 'none';
      clearInterval(pollTimer);
    }} else if (data.status === 'error') {{
      document.getElementById('status-text').innerText = 'Error';
      document.getElementById('dl-btn').disabled = false;
      document.getElementById('cancel-btn').style.display = 'none';
      clearInterval(pollTimer);
    }}
  }}

  loadPrefs();
  autoFillClipboard();
</script>
</body>
</html>
"""


def cleanup_tmp():
    for path in glob.glob(os.path.join(TMP_DIR, "*")):
        try:
            if os.path.isfile(path):
                os.remove(path)
            else:
                shutil.rmtree(path, ignore_errors=True)
        except OSError:
            pass


def open_share_sheet(filepath):
    if not filepath or not os.path.exists(filepath):
        return False, "File not found"
    last_err = ""
    for cmd_name in ("share", "open"):
        try:
            subprocess.Popen(
                [cmd_name, filepath],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            return True, ""
        except Exception as e:
            last_err = f"{cmd_name}: {e}"
    return False, last_err or "Share command unavailable"


def run_ytdlp(url, mode, quality, audio_format, embed_metadata, trim_titles):
    global active_proc, cancel_requested
    cancel_requested = False
    state["status"] = "downloading"
    state["progress"] = 0
    state["log"] = "Preparing..."
    state["file"] = ""
    state["filename"] = ""

    cleanup_tmp()

    cmd = ["yt-dlp", "--newline", "--no-playlist", "-P", TMP_DIR, "-o", "%(title)s.%(ext)s"]
    if trim_titles:
        cmd += ["--trim-filenames", "60"]
    if embed_metadata:
        cmd += ["--embed-metadata"]

    if mode == "audio":
        if audio_format == "aac":
            cmd += ["-f", "bestaudio[acodec^=aac]/bestaudio[ext=aac]/bestaudio[ext=m4a]/bestaudio"]
        else:
            cmd += ["-f", "bestaudio[ext=m4a]/bestaudio"]
    else:
        if quality == "1080":
            cmd += ["-f", "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best"]
        elif quality == "720":
            cmd += ["-f", "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best"]
        else:
            cmd += ["-f", "best[ext=mp4]/best"]

    cmd += ["--print", "after_move:filepath", url]

    last_path = ""
    try:
        with proc_lock:
            active_proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1
            )
        for line in active_proc.stdout:
            line = line.strip()
            if not line:
                continue
            if line.startswith(TMP_DIR) and os.path.exists(line):
                last_path = line
                continue
            state["log"] = line
            if "[download]" in line and "%" in line:
                try:
                    state["progress"] = float(line.split("%")[0].split()[-1])
                except ValueError:
                    pass
        active_proc.wait()

        if cancel_requested:
            state["status"] = "cancelled"
            state["log"] = "Download stopped."
            cleanup_tmp()
        elif active_proc.returncode == 0:
            if not last_path:
                files = sorted(
                    (f for f in glob.glob(os.path.join(TMP_DIR, "*")) if os.path.isfile(f)),
                    key=os.path.getmtime,
                    reverse=True,
                )
                last_path = files[0] if files else ""
            state["file"] = last_path
            state["filename"] = os.path.basename(last_path) if last_path else ""
            state["progress"] = 100
            state["status"] = "done"
            state["log"] = state["filename"] or "Finished"
        else:
            state["status"] = "error"
    except Exception as e:
        state["status"] = "error"
        state["log"] = str(e)
    finally:
        with proc_lock:
            active_proc = None


def run_update_ytdlp():
    state["updating_ytdlp"] = True
    state["ytdlp_update_ok"] = False
    state["ytdlp_update_log"] = "Checking installed version..."
    try:
        current = get_ytdlp_version()
        state["ytdlp_version"] = current
        state["ytdlp_update_log"] = f"Installed: {current}\nChecking PyPI..."
        req = urllib.request.Request(
            "https://pypi.org/pypi/yt-dlp/json",
            headers={"User-Agent": f"yt-gui/{APP_VERSION}"},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            latest = json.loads(resp.read().decode("utf-8"))["info"]["version"]

        if current == latest:
            state["ytdlp_update_ok"] = True
            state["ytdlp_update_log"] = f"yt-dlp is up to date ({current})"
            return

        state["ytdlp_update_log"] = f"Update found: {current} -> {latest}\nUpdating via pip..."
        proc = subprocess.Popen(
            [sys.executable, "-m", "pip", "install", "-U", "yt-dlp"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        lines = [state["ytdlp_update_log"]]
        for line in proc.stdout:
            line = line.strip()
            if not line:
                continue
            lines.append(line)
            state["ytdlp_update_log"] = "\n".join(lines[-8:])
        proc.wait(timeout=120)
        if proc.returncode == 0:
            state["ytdlp_version"] = latest
            state["ytdlp_update_ok"] = True
            state["ytdlp_update_log"] = f"Updated yt-dlp to {latest}"
        else:
            state["ytdlp_update_log"] += f"\n(pip exited with code {proc.returncode})"
    except Exception as e:
        state["ytdlp_update_log"] = f"Update check failed:\n{e}"
    finally:
        state["updating_ytdlp"] = False


def parse_version(v):
    return tuple(int(x) for x in re.findall(r"\d+", v))


def run_update_gui():
    state["updating_gui"] = True
    state["gui_update_ok"] = False
    state["gui_update_log"] = "Checking GitHub..."
    try:
        # Request only the first 2KB so check finishes instantly
        req = urllib.request.Request(
            GITHUB_RAW_URL,
            headers={
                "User-Agent": f"yt-gui/{APP_VERSION}",
                "Range": "bytes=0-2048",
            },
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            remote_code = resp.read().decode("utf-8")

        match = re.search(r'APP_VERSION\s*=\s*"([^"]+)"', remote_code)
        if not match:
            state["gui_update_log"] = "Could not read version from GitHub."
            return

        latest = match.group(1)
        if parse_version(latest) <= parse_version(APP_VERSION):
            state["gui_update_ok"] = True
            state["gui_update_log"] = f"yt-gui is up to date ({APP_VERSION})"
            return

        state["gui_update_log"] = f"Update found: {APP_VERSION} -> {latest}\nDownloading script..."
        # Download full code only when an update exists
        req_full = urllib.request.Request(
            GITHUB_RAW_URL,
            headers={"User-Agent": f"yt-gui/{APP_VERSION}"},
        )
        with urllib.request.urlopen(req_full, timeout=10) as resp:
            full_code = resp.read().decode("utf-8")

        script_path = os.path.abspath(__file__)
        tmp_path = script_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(full_code)
        os.replace(tmp_path, script_path)

        state["gui_update_ok"] = True
        state["gui_update_log"] = f"Updated to v{latest} — restart yt-gui"
    except Exception as e:
        state["gui_update_log"] = f"Update check failed:\n{e}"
    finally:
        state["updating_gui"] = False


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _json(self, obj, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode("utf-8"))

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_UI.encode("utf-8"))
        elif self.path == "/status":
            self._json(state)
        elif self.path == "/file":
            fp = state.get("file", "")
            if fp and os.path.exists(fp):
                mime = mimetypes.guess_type(fp)[0] or "application/octet-stream"
                self.send_response(200)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(os.path.getsize(fp)))
                self.send_header(
                    "Content-Disposition",
                    f'attachment; filename="{os.path.basename(fp)}"',
                )
                self.end_headers()
                with open(fp, "rb") as f:
                    shutil.copyfileobj(f, self.wfile)
            else:
                self.send_response(404)
                self.end_headers()
        elif self.path == "/clipboard":
            try:
                res = subprocess.run(["pbpaste"], capture_output=True, text=True, timeout=2)
                self._json({"url": res.stdout.strip()})
            except Exception:
                self._json({"url": ""})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path == "/download":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            threading.Thread(
                target=run_ytdlp,
                args=(
                    body.get("url", ""),
                    body.get("mode", "video"),
                    body.get("quality", "best"),
                    body.get("audioFormat", "aac"),
                    bool(body.get("embedMetadata", False)),
                    bool(body.get("trimTitles", False)),
                ),
                daemon=True,
            ).start()
            self._json({"ok": True})
        elif self.path == "/cancel":
            global cancel_requested
            cancel_requested = True
            with proc_lock:
                if active_proc and active_proc.poll() is None:
                    active_proc.terminate()
            self._json({"ok": True})
        elif self.path == "/share":
            ok, err = open_share_sheet(state.get("file", ""))
            self._json({"ok": ok, "error": err})
        elif self.path == "/open-shortcuts":
            try:
                subprocess.Popen(["open", "shortcuts://"])
                self._json({"ok": True})
            except Exception:
                self._json({"ok": False})
        elif self.path == "/copy-command":
            try:
                subprocess.run(["pbcopy"], input="yt-gui", text=True, timeout=2)
                self._json({"ok": True})
            except Exception:
                self._json({"ok": False})
        elif self.path == "/update-ytdlp":
            if not state["updating_ytdlp"]:
                threading.Thread(target=run_update_ytdlp, daemon=True).start()
            self._json({"ok": True})
        elif self.path == "/update-gui":
            if not state["updating_gui"]:
                threading.Thread(target=run_update_gui, daemon=True).start()
            self._json({"ok": True})
        else:
            self.send_response(404)
            self.end_headers()


if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    url = f"http://127.0.0.1:{PORT}"
    subprocess.Popen(["internalbrowser", url])

    print(f"yt-gui v{APP_VERSION} (yt-dlp {YTDLP_VERSION}) opened inside a-Shell mini at {url}")
    print("Keep this window active or press Ctrl+C to stop.")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        httpd.shutdown()