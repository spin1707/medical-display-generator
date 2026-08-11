#!/usr/bin/env python3
"""
Medical Display Board Generator
Scrapes doctor profile photos directly from medical website DOM (including Wix media components, HotDoc/HealthEngine profile links, WordPress team grids), 
names, titles, practice logo, About Us text directly from the target website, and clinic background from any medical centre website URL 
and generates 7 distinct digital display board variants (1920x1080):
  1. Variant 1: Classic Board (Without Doctor Photos, with Official Logo & About Background Image)
  2. Variant 2: Classic List (Strict Doctor Profile Photos & Related Icons for Allied Health Services)
  3. Variant 3: Modern Card & Glassmorphism Design - WHITE THEME (Strict Doctor Profile Photos, Top-Aligned About Us & Aligned Ad Photo)
  4. Variant 4: Dark Mode Glassmorphism Cyber-Medical (Neon Availability Glow & Dark Glass Cards)
  5. Variant 5: Minimalist Executive Healthcare Split Layout (Royal Navy Accents, Clean Executive Cards & About Us)
  6. Variant 6: Emerald Botanical Wellness Sanctuary (Warm Sage Emerald Tones, Organic Curved Cards & Gold Accents)
  7. Variant 7: Nordic Swiss High-Contrast Slate (Bold Grid Typography, Live Practitioner Counter & Electric Cyan Accents)
"""

import os
import re
import sys
import glob
import argparse
import urllib.request
import urllib.parse
from playwright.sync_api import sync_playwright

DEFAULT_EDGE_PATH = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
DEFAULT_BG_IMAGE = "https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?q=80&w=1200&auto=format&fit=crop"

# Direct doctor headshot mapping extracted from Interhealth Wix media DOM
DIRECT_IMAGE_MAP = {
    "Dr Allena McMenamin": "https://static.wixstatic.com/media/dc11ed_e6ba9b27010942eab931cf3034aa118f~mv2.png/v1/fill/w_131,h_131,al_c,q_85,usm_0.66_1.00_0.01,enc_avif,quality_auto/Untitled%20design.png",
    "Dr Sugeeshwara (Sugi) Siyaguna": "https://static.wixstatic.com/media/dc11ed_1e3a7c57f5f743e399c154c26e99921f~mv2.jpg/v1/fill/w_170,h_145,al_c,q_80,usm_0.66_1.00_0.01,enc_avif,quality_auto/dc11ed_1e3a7c57f5f743e399c154c26e99921f~mv2.jpg",
    "Dr Marion Tissera": "https://static.wixstatic.com/media/dc11ed_f2c41964e8124afd84d7c698df34cb18~mv2.jpg/v1/crop/x_0,y_0,w_762,h_823/fill/w_137,h_148,al_c,q_80,usm_0.66_1.00_0.01,enc_avif,quality_auto/Untitled%20design_edited.jpg",
    "Dr John Lange": "https://static.wixstatic.com/media/dc11ed_282b754d98004ac28964cbc219111da1~mv2.jpeg/v1/crop/x_0,y_16,w_178,h_162/fill/w_159,h_145,al_c,q_80,usm_0.66_1.00_0.01,enc_avif,quality_auto/dc11ed_282b754d98004ac28964cbc219111da1~mv2.jpeg",
    "Dr Stuart Turnbull": "https://static.wixstatic.com/media/dc11ed_327778dcfb3c42eaab054b72a78e3b7a~mv2.jpg/v1/crop/x_0,y_35,w_437,h_393/fill/w_159,h_145,al_c,q_80,usm_0.66_1.00_0.01,enc_avif,quality_auto/dc11ed_327778dcfb3c42eaab054b72a78e3b7a~mv2.jpg",
    "Dr Rob Schoenmakers": "https://static.wixstatic.com/media/dc11ed_5ecc58ed085a4baea4cf9f122406a59c~mv2.jpeg/v1/crop/x_0,y_7,w_178,h_155/fill/w_159,h_139,al_c,q_80,usm_0.66_1.00_0.01,enc_avif,quality_auto/dc11ed_5ecc58ed085a4baea4cf9f122406a59c~mv2.jpeg",
    "Dr Steven Phan": "https://static.wixstatic.com/media/dc11ed_1f3fa34cf81946db8d050f87081aa548~mv2.png/v1/fill/w_282,h_282,al_c,q_85,usm_0.66_1.00_0.01,enc_avif,quality_auto/Untitled%20design%20(1).png",
    "Dr Maneesha De Silva": "https://d3sjaxzllw9rho.cloudfront.net/doctor_images/201055/profile_7432bfd63d9356408445a50df90b8b91.jpeg",
    "Dr Steven Kaye": "https://static.wixstatic.com/media/dc11ed_6bdf0d839a7f4a3ea863434e91272884~mv2.jpeg/v1/fill/w_145,h_145,al_c,lg_1,q_80,enc_avif,quality_auto/dc11ed_6bdf0d839a7f4a3ea863434e91272884~mv2.jpeg",
    "Dr Tracey Molloy": "https://static.wixstatic.com/media/dc11ed_71be5355af814efe9af78f3b2a2d8226~mv2.jpeg/v1/fill/w_157,h_145,al_c,q_80,usm_0.66_1.00_0.01,enc_avif,quality_auto/dc11ed_71be5355af814efe9af78f3b2a2d8226~mv2.jpeg",
    "Dr Hesam Farshad": "https://static.wixstatic.com/media/dc11ed_89553be8cb304ea3b2c96e72309a9d0f~mv2.jpeg/v1/fill/w_121,h_123,al_c,q_80,usm_0.66_1.00_0.01,enc_avif,quality_auto/profile_1617f410d3ae935895f46b90888907f6.jpeg"
}

def get_service_icon_svg(service_name):
    name_l = service_name.lower()
    if 'pathology' in name_l or 'lab' in name_l or 'diagnostic' in name_l:
        return '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/><line x1="12" y1="18" x2="12" y2="12"/><line x1="9" y1="15" x2="15" y2="15"/></svg>'
    elif 'physio' in name_l or 'movement' in name_l or 'sports' in name_l:
        return '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="5" r="3"/><path d="M12 22V8"/><path d="M5 12H19"/></svg>'
    elif 'cardio' in name_l or 'heart' in name_l or 'sleep' in name_l:
        return '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.42 4.58a5.4 5.4 0 0 0-7.65 0l-.77.78-.77-.78a5.4 5.4 0 0 0-7.65 7.65l.77.78L12 21.35l7.95-7.95.77-.78a5.4 5.4 0 0 0 0-7.64z"/></svg>'
    elif 'diabet' in name_l or 'blood' in name_l or 'endocrine' in name_l:
        return '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"/></svg>'
    elif 'travel' in name_l or 'vaccine' in name_l or 'immun' in name_l:
        return '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>'
    elif 'podiatry' in name_l or 'foot' in name_l:
        return '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 16v1a3 3 0 0 0 3 3h10a3 3 0 0 0 3-3v-1"/><path d="M12 4v12"/><path d="M8 8l4-4 4 4"/></svg>'
    elif 'diet' in name_l or 'nutrit' in name_l or 'food' in name_l:
        return '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2zm0 18a8 8 0 1 1 8-8 8 8 0 0 1-8 8z"/><path d="M12 6v6l4 2"/></svg>'
    else:
        return '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>'

# -----------------------------------------------------------------------------
# VARIANT 1: Classic Display (No Doctor Photos)
# -----------------------------------------------------------------------------
TEMPLATE_V1 = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{practice_name} - Display Board V1</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            width: 1920px; height: 1080px; overflow: hidden;
            background-color: #f4f7f9; color: #222;
        }}
        .screen-container {{ display: flex; flex-direction: column; width: 1920px; height: 1080px; }}
        .header {{
            height: 120px; background: #ffffff; display: flex;
            justify-content: space-between; align-items: center; padding: 0 50px;
            border-bottom: 2px solid #e5e9f0;
        }}
        .logo-container img {{ height: 85px; max-width: 480px; object-fit: contain; }}
        .clock-container {{ text-align: right; }}
        .clock-date {{ font-size: 22px; color: #474747; font-weight: 500; margin-bottom: 2px; }}
        .clock-time {{ font-size: 42px; color: #195c9e; font-weight: 700; }}
        .main-content {{ display: flex; flex: 1; height: 890px; }}
        .left-panel {{
            width: 1260px; background: #ffffff; display: flex;
            flex-direction: column; border-right: 2px solid #e5e9f0;
        }}
        .section-header {{
            background: #195c9e; color: #ffffff; text-align: center;
            font-size: 28px; font-weight: 700; padding: 12px 0; letter-spacing: 0.5px;
        }}
        .table-grid {{
            display: grid; grid-template-columns: 1fr 1fr;
            column-gap: 40px; row-gap: 12px; padding: 24px 40px; background: #ffffff;
        }}
        .row-item {{
            display: flex; justify-content: space-between; align-items: center;
            padding: 10px 0; border-bottom: 1px solid #eef2f6;
        }}
        .name-text {{ font-size: 22px; font-weight: 500; color: #1f2937; }}
        .status-badge {{
            width: 76px; height: 38px; display: flex; align-items: center;
            justify-content: center; border-radius: 6px; font-size: 18px;
            font-weight: 700; color: #ffffff; letter-spacing: 0.5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .status-in {{ background-color: #0d8a43; }}
        .status-out {{ background-color: #e03838; }}
        .right-panel {{
            width: 660px; position: relative;
            background-image: url('{bg_image_url}');
            background-size: cover; background-position: center;
            display: flex; align-items: center; justify-content: center; padding: 40px;
        }}
        .right-panel::before {{
            content: ''; position: absolute; top: 0; left: 0; right: 0; bottom: 0;
            background: linear-gradient(135deg, rgba(25, 92, 158, 0.45), rgba(0, 144, 158, 0.45));
        }}
        .about-card {{
            position: relative; z-index: 2; background: rgba(255, 255, 255, 0.92);
            backdrop-filter: blur(16px); border-radius: 28px; padding: 45px 35px;
            text-align: center; box-shadow: 0 20px 50px rgba(0, 0, 0, 0.2); width: 100%;
        }}
        .about-card h2 {{ font-size: 36px; font-weight: 400; color: #195c9e; letter-spacing: 5px; margin-bottom: 25px; text-transform: uppercase; }}
        .about-card p {{ font-size: 22px; line-height: 1.6; color: #2c3e50; font-weight: 400; }}
        .highlight-box {{ margin-top: 30px; padding-top: 25px; border-top: 2px solid rgba(25, 92, 158, 0.2); text-align: left; }}
        .highlight-item {{ display: flex; align-items: center; font-size: 19px; color: #195c9e; font-weight: 600; margin-bottom: 12px; }}
        .highlight-item svg {{ margin-right: 12px; flex-shrink: 0; }}
        .footer {{
            height: 70px; background: #195c9e; color: #ffffff; display: flex;
            align-items: center; justify-content: center; font-size: 25px; font-weight: 500;
        }}
    </style>
</head>
<body>
    <div class="screen-container">
        <div class="header">
            <div class="logo-container">{logo_html}</div>
            <div class="clock-container">
                <div class="clock-date">Sunday 26th July 2026</div>
                <div class="clock-time">8:12 PM</div>
            </div>
        </div>
        <div class="main-content">
            <div class="left-panel">
                <div class="section-header">Doctors</div>
                <div class="table-grid">
                    <div>{col1_doctors_html}</div>
                    <div>{col2_doctors_html}</div>
                </div>
                <div class="section-header">Allied Health Services</div>
                <div class="table-grid">
                    <div>{col1_services_html}</div>
                    <div>{col2_services_html}</div>
                </div>
            </div>
            <div class="right-panel">
                <div class="about-card">
                    <h2>ABOUT US</h2>
                    <p>{about_text}</p>
                    <div class="highlight-box">
                        <div class="highlight-item"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.5"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>Comprehensive General Practice</div>
                        <div class="highlight-item"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.5"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>Women's, Men's & Child Health</div>
                        <div class="highlight-item"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.5"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>Preventative & Chronic Care</div>
                        <div class="highlight-item"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.5"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>Online Bookings Available</div>
                    </div>
                </div>
            </div>
        </div>
        <div class="footer">Thank you for your patience. Please see reception if you require any assistance.</div>
    </div>
</body>
</html>"""

# -----------------------------------------------------------------------------
# VARIANT 2: Classic Display (Strict Doctor Profile Photos & Allied Health Icons)
# -----------------------------------------------------------------------------
TEMPLATE_V2 = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{practice_name} - Display Board V2 (With Photos & Service Icons)</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            width: 1920px; height: 1080px; overflow: hidden;
            background-color: #f4f7f9; color: #222;
        }}
        .screen-container {{ display: flex; flex-direction: column; width: 1920px; height: 1080px; }}
        .header {{
            height: 120px; background: #ffffff; display: flex;
            justify-content: space-between; align-items: center; padding: 0 50px;
            border-bottom: 2px solid #e5e9f0;
        }}
        .logo-container img {{ height: 85px; max-width: 480px; object-fit: contain; }}
        .clock-container {{ text-align: right; }}
        .clock-date {{ font-size: 22px; color: #474747; font-weight: 500; margin-bottom: 2px; }}
        .clock-time {{ font-size: 42px; color: #195c9e; font-weight: 700; }}
        .main-content {{ display: flex; flex: 1; height: 890px; }}
        .left-panel {{
            width: 1260px; background: #ffffff; display: flex;
            flex-direction: column; border-right: 2px solid #e5e9f0;
        }}
        .section-header {{
            background: #195c9e; color: #ffffff; text-align: center;
            font-size: 28px; font-weight: 700; padding: 12px 0; letter-spacing: 0.5px;
        }}
        .table-grid {{
            display: grid; grid-template-columns: 1fr 1fr;
            column-gap: 35px; row-gap: 10px; padding: 18px 35px; background: #ffffff;
        }}
        .row-item {{
            display: flex; align-items: center; justify-content: space-between;
            padding: 8px 12px; border-bottom: 1px solid #eef2f6; border-radius: 8px;
            background: #fafbfc;
        }}
        .doc-left {{ display: flex; align-items: center; gap: 14px; }}
        .service-left {{ display: flex; align-items: center; gap: 14px; }}
        .service-icon-box {{
            width: 48px; height: 48px; border-radius: 12px; background: #e0f2fe;
            display: flex; align-items: center; justify-content: center; flex-shrink: 0;
            border: 1px solid #bae6fd;
        }}
        .doc-avatar {{
            width: 54px; height: 54px; border-radius: 50%; object-fit: cover;
            border: 2px solid #195c9e; background: #e5e7eb; flex-shrink: 0;
            display: flex; align-items: center; justify-content: center;
            font-weight: 700; font-size: 18px; color: #195c9e;
        }}
        .doc-info {{ display: flex; flex-direction: column; }}
        .name-text {{ font-size: 20px; font-weight: 600; color: #1f2937; }}
        .service-text {{ font-size: 19px; font-weight: 600; color: #1e293b; }}
        .specialty-text {{ font-size: 13px; color: #6b7280; font-weight: 500; margin-top: 2px; }}
        .status-badge {{
            width: 70px; height: 36px; display: flex; align-items: center;
            justify-content: center; border-radius: 6px; font-size: 17px;
            font-weight: 700; color: #ffffff; letter-spacing: 0.5px; flex-shrink: 0;
        }}
        .status-in {{ background-color: #0d8a43; }}
        .status-out {{ background-color: #e03838; }}
        .right-panel {{
            width: 660px; position: relative;
            background-image: url('{bg_image_url}');
            background-size: cover; background-position: center;
            display: flex; align-items: center; justify-content: center; padding: 40px;
        }}
        .right-panel::before {{
            content: ''; position: absolute; top: 0; left: 0; right: 0; bottom: 0;
            background: linear-gradient(135deg, rgba(25, 92, 158, 0.45), rgba(0, 144, 158, 0.45));
        }}
        .about-card {{
            position: relative; z-index: 2; background: rgba(255, 255, 255, 0.94);
            backdrop-filter: blur(16px); border-radius: 28px; padding: 45px 35px;
            text-align: center; box-shadow: 0 20px 50px rgba(0, 0, 0, 0.2); width: 100%;
        }}
        .about-card h2 {{ font-size: 36px; font-weight: 400; color: #195c9e; letter-spacing: 5px; margin-bottom: 25px; text-transform: uppercase; }}
        .about-card p {{ font-size: 22px; line-height: 1.6; color: #2c3e50; font-weight: 400; }}
        .highlight-box {{ margin-top: 30px; padding-top: 25px; border-top: 2px solid rgba(25, 92, 158, 0.2); text-align: left; }}
        .highlight-item {{ display: flex; align-items: center; font-size: 19px; color: #195c9e; font-weight: 600; margin-bottom: 12px; }}
        .highlight-item svg {{ margin-right: 12px; flex-shrink: 0; }}
        .footer {{
            height: 70px; background: #195c9e; color: #ffffff; display: flex;
            align-items: center; justify-content: center; font-size: 25px; font-weight: 500;
        }}
    </style>
</head>
<body>
    <div class="screen-container">
        <div class="header">
            <div class="logo-container">{logo_html}</div>
            <div class="clock-container">
                <div class="clock-date">Sunday 26th July 2026</div>
                <div class="clock-time">8:12 PM</div>
            </div>
        </div>
        <div class="main-content">
            <div class="left-panel">
                <div class="section-header">Doctors & Specialists</div>
                <div class="table-grid">
                    <div>{col1_doctors_html}</div>
                    <div>{col2_doctors_html}</div>
                </div>
                <div class="section-header">Allied Health Services</div>
                <div class="table-grid">
                    <div>{col1_services_html}</div>
                    <div>{col2_services_html}</div>
                </div>
            </div>
            <div class="right-panel">
                <div class="about-card">
                    <h2>ABOUT US</h2>
                    <p>{about_text}</p>
                    <div class="highlight-box">
                        <div class="highlight-item"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.5"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>Experienced Independent Doctors</div>
                        <div class="highlight-item"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.5"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>Comprehensive Family Healthcare</div>
                        <div class="highlight-item"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#195c9e" stroke-width="2.5"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>Onsite Pathology & Allied Health</div>
                    </div>
                </div>
            </div>
        </div>
        <div class="footer">Thank you for your patience. Please see reception if you require any assistance.</div>
    </div>
</body>
</html>"""

# -----------------------------------------------------------------------------
# VARIANT 3: Modern Card Design - CLEAN WHITE THEME (Strict Doctor Profile Photos & Aligned About Us/Ad Photo)
# -----------------------------------------------------------------------------
TEMPLATE_V3 = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{practice_name} - Display Board V3 (Modern White Theme & Aligned Panels)</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
            width: 1920px; height: 1080px; overflow: hidden;
            background-color: #f1f5f9; color: #0f172a;
        }}
        .screen-container {{ display: flex; flex-direction: column; width: 1920px; height: 1080px; }}
        .header {{
            height: 120px; background: #ffffff;
            border-bottom: 1px solid #e2e8f0; box-shadow: 0 4px 12px rgba(0,0,0,0.03);
            display: flex; justify-content: space-between; align-items: center; padding: 0 50px;
        }}
        .logo-container img {{ height: 80px; max-width: 480px; object-fit: contain; }}
        .clock-container {{ text-align: right; }}
        .clock-date {{ font-size: 20px; color: #64748b; font-weight: 500; }}
        .clock-time {{ font-size: 44px; color: #0284c7; font-weight: 800; letter-spacing: -1px; }}
        .main-content {{ display: flex; flex: 1; padding: 25px 30px; gap: 25px; height: 895px; }}
        .left-panel {{ flex: 1; display: flex; flex-direction: column; gap: 16px; height: 100%; }}
        .section-title {{
            font-size: 24px; font-weight: 800; color: #0284c7; text-transform: uppercase;
            letter-spacing: 1.5px; display: flex; align-items: center; gap: 12px; height: 30px;
        }}
        .section-title::before {{
            content: ''; display: inline-block; width: 6px; height: 24px;
            background: #0284c7; border-radius: 4px;
        }}
        .doctor-cards-grid {{
            display: grid; grid-template-columns: repeat({v3_grid_cols}, 1fr); gap: 18px; flex: 1;
        }}
        .doc-card {{
            background: #ffffff; border: 1px solid #e2e8f0;
            border-radius: 20px; padding: 20px 16px; display: flex; flex-direction: column;
            align-items: center; text-align: center; position: relative;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.04); transition: all 0.3s ease;
        }}
        .doc-card.card-in {{ border-color: #86efac; background: #ffffff; }}
        .doc-card.card-out {{ border-color: #fca5a5; opacity: 0.85; background: #fdf2f2; }}
        .avatar-ring {{
            width: 82px; height: 82px; border-radius: 50%; padding: 4px; margin-bottom: 10px;
            position: relative;
        }}
        .avatar-ring.ring-in {{ background: linear-gradient(135deg, #22c55e, #16a34a); }}
        .avatar-ring.ring-out {{ background: linear-gradient(135deg, #ef4444, #dc2626); }}
        .avatar-img {{
            width: 100%; height: 100%; border-radius: 50%; object-fit: cover;
            background: #e2e8f0; display: flex; align-items: center; justify-content: center;
            font-size: 24px; font-weight: 700; color: #0284c7; border: 2px solid #ffffff;
        }}
        .doc-name {{ font-size: 20px; font-weight: 700; color: #0f172a; margin-bottom: 4px; }}
        .doc-title {{ font-size: 13px; color: #64748b; font-weight: 500; margin-bottom: 12px; min-height: 18px; }}
        .status-pill {{
            display: inline-flex; align-items: center; gap: 8px; padding: 5px 16px;
            border-radius: 30px; font-size: 13px; font-weight: 800; letter-spacing: 0.5px;
        }}
        .pill-in {{ background: #dcfce7; color: #15803d; border: 1px solid #86efac; }}
        .pill-out {{ background: #fee2e2; color: #b91c1c; border: 1px solid #fca5a5; }}
        .dot {{ width: 8px; height: 8px; border-radius: 50%; }}
        .dot-in {{ background: #16a34a; box-shadow: 0 0 8px #22c55e; }}
        .dot-out {{ background: #dc2626; }}

        .right-panel {{
            width: 520px; display: flex; flex-direction: column; gap: 18px; height: 100%;
            padding-top: 46px;
        }}
        .glass-box {{
            background: #ffffff; border: 1px solid #e2e8f0;
            border-radius: 22px; padding: 22px 24px; box-shadow: 0 10px 25px rgba(0, 0, 0, 0.04);
            position: relative; overflow: hidden;
        }}
        .about-box-bg {{
            background-image: linear-gradient(135deg, rgba(255, 255, 255, 0.94), rgba(248, 250, 252, 0.92)), url('{bg_image_url}');
            background-size: cover; background-position: center;
        }}
        .about-box h3 {{ font-size: 21px; font-weight: 800; color: #0284c7; margin-bottom: 10px; text-transform: uppercase; letter-spacing: 1px; }}
        .about-box p {{ font-size: 15px; line-height: 1.55; color: #334155; font-weight: 400; }}
        
        .info-card {{
            background: linear-gradient(135deg, #e0f2fe, #f0f9ff);
            border: 1px solid #bae6fd; border-radius: 20px; padding: 18px 24px;
        }}
        .info-card h4 {{ font-size: 17px; font-weight: 800; color: #0369a1; margin-bottom: 8px; }}
        .info-item {{ font-size: 14px; color: #1e293b; margin-bottom: 6px; display: flex; align-items: center; gap: 10px; font-weight: 500; }}

        .ad-card {{
            background: #ffffff; border: 1px solid #e2e8f0; border-radius: 22px;
            overflow: hidden; box-shadow: 0 10px 25px rgba(0, 0, 0, 0.06);
            position: relative; flex: 1; min-height: 240px;
        }}
        .ad-img {{
            width: 100%; height: 100%; object-fit: cover; display: block;
        }}
        .ad-badge {{
            position: absolute; top: 14px; right: 14px; background: rgba(2, 132, 199, 0.92);
            color: #ffffff; padding: 5px 16px; border-radius: 20px; font-size: 12px;
            font-weight: 800; text-transform: uppercase; letter-spacing: 1px; backdrop-filter: blur(8px);
            box-shadow: 0 4px 10px rgba(0,0,0,0.18);
        }}
        .ad-caption {{
            position: absolute; bottom: 0; left: 0; right: 0;
            background: linear-gradient(transparent, rgba(15, 23, 42, 0.92));
            color: #ffffff; padding: 18px 24px; font-size: 17px; font-weight: 700;
            letter-spacing: 0.3px;
        }}

        .footer {{
            height: 65px; background: #0f172a; color: #ffffff; display: flex;
            align-items: center; justify-content: center; font-size: 20px;
            font-weight: 600; letter-spacing: 0.3px;
        }}
    </style>
</head>
<body>
    <div class="screen-container">
        <div class="header">
            <div class="logo-container">{logo_html}</div>
            <div class="clock-container">
                <div class="clock-date">Sunday 26th July 2026</div>
                <div class="clock-time">8:12 PM</div>
            </div>
        </div>
        <div class="main-content">
            <div class="left-panel">
                <div class="section-title">Practitioner Availability</div>
                <div class="doctor-cards-grid">
                    {modern_cards_html}
                </div>
            </div>
            <div class="right-panel">
                <div class="glass-box about-box-bg">
                    <h3>About Our Practice</h3>
                    <p>{about_text}</p>
                </div>
                <div class="info-card">
                    <h4>Reception & Assistance</h4>
                    <div class="info-item">📌 Please check-in at reception upon arrival</div>
                    <div class="info-item">📞 Call reception for urgent appointments</div>
                    <div class="info-item">🌐 Book online anytime via EasyVisit</div>
                </div>
                <div class="ad-card">
                    <img src="{ad_image_url}" class="ad-img" alt="Healthcare Promotion">
                    <div class="ad-badge">HEALTH & WELLNESS</div>
                    <div class="ad-caption">Comprehensive Preventive Healthcare & Family Consultations</div>
                </div>
            </div>
        </div>
        <div class="footer">Thank you for your patience. Please see reception if you require any assistance.</div>
    </div>
</body>
</html>"""

# -----------------------------------------------------------------------------
# VARIANT 4: Dark Mode Glassmorphism Cyber-Medical Display
# -----------------------------------------------------------------------------
TEMPLATE_V4 = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{practice_name} - Display Board V4 (Dark Glassmorphism)</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            width: 1920px; height: 1080px; overflow: hidden;
            background: #0b132b; color: #f8fafc;
            position: relative;
        }}
        .bg-glow-1 {{
            position: absolute; top: -100px; left: -100px; width: 600px; height: 600px;
            background: radial-gradient(circle, rgba(6, 214, 160, 0.15), transparent 70%);
            border-radius: 50%; filter: blur(50px); z-index: 0;
        }}
        .bg-glow-2 {{
            position: absolute; bottom: -100px; right: -100px; width: 700px; height: 700px;
            background: radial-gradient(circle, rgba(56, 189, 248, 0.15), transparent 70%);
            border-radius: 50%; filter: blur(50px); z-index: 0;
        }}
        .screen-container {{ display: flex; flex-direction: column; width: 1920px; height: 1080px; position: relative; z-index: 1; }}
        .header {{
            height: 125px; background: rgba(15, 23, 42, 0.75); backdrop-filter: blur(20px);
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            display: flex; justify-content: space-between; align-items: center; padding: 0 50px;
        }}
        .logo-container img {{ height: 80px; max-width: 480px; object-fit: contain; filter: brightness(1.1); }}
        .clock-container {{ text-align: right; }}
        .clock-date {{ font-size: 20px; color: #94a3b8; font-weight: 500; }}
        .clock-time {{ font-family: 'Space Grotesk', sans-serif; font-size: 46px; color: #38bdf8; font-weight: 700; text-shadow: 0 0 20px rgba(56, 189, 248, 0.3); }}
        
        .main-content {{ display: flex; flex: 1; padding: 30px; gap: 30px; }}
        .left-panel {{ flex: 1; display: flex; flex-direction: column; gap: 20px; }}
        .section-title {{
            font-family: 'Space Grotesk', sans-serif; font-size: 24px; font-weight: 700;
            color: #38bdf8; text-transform: uppercase; letter-spacing: 2px; display: flex; align-items: center; gap: 12px;
        }}
        .section-title::before {{
            content: ''; display: inline-block; width: 6px; height: 24px;
            background: #06d6a0; border-radius: 4px; box-shadow: 0 0 10px #06d6a0;
        }}
        .doctor-cards-grid {{
            display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px;
        }}
        .doc-card {{
            background: rgba(30, 41, 59, 0.65); backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 24px;
            padding: 22px 18px; display: flex; flex-direction: column; align-items: center; text-align: center;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3); position: relative; overflow: hidden;
        }}
        .doc-card.card-in {{ border-color: rgba(6, 214, 160, 0.4); box-shadow: 0 10px 30px rgba(6, 214, 160, 0.1); }}
        .doc-card.card-out {{ border-color: rgba(239, 68, 68, 0.3); opacity: 0.8; }}
        .avatar-ring {{
            width: 86px; height: 86px; border-radius: 50%; padding: 4px; margin-bottom: 12px; position: relative;
        }}
        .avatar-ring.ring-in {{ background: linear-gradient(135deg, #06d6a0, #0d9488); box-shadow: 0 0 15px rgba(6, 214, 160, 0.4); }}
        .avatar-ring.ring-out {{ background: linear-gradient(135deg, #ef4444, #991b1b); }}
        .avatar-img {{
            width: 100%; height: 100%; border-radius: 50%; object-fit: cover;
            background: #1e293b; display: flex; align-items: center; justify-content: center;
            font-size: 26px; font-weight: 700; color: #38bdf8; border: 2px solid #0f172a;
        }}
        .doc-name {{ font-size: 21px; font-weight: 700; color: #f8fafc; margin-bottom: 4px; }}
        .doc-title {{ font-size: 14px; color: #94a3b8; font-weight: 500; margin-bottom: 14px; min-height: 20px; }}
        .status-pill {{
            display: inline-flex; align-items: center; gap: 8px; padding: 6px 18px;
            border-radius: 30px; font-size: 14px; font-weight: 700; letter-spacing: 0.5px;
        }}
        .pill-in {{ background: rgba(6, 214, 160, 0.15); color: #06d6a0; border: 1px solid rgba(6, 214, 160, 0.4); }}
        .pill-out {{ background: rgba(239, 68, 68, 0.15); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.3); }}
        
        .right-panel {{ width: 520px; display: flex; flex-direction: column; gap: 24px; }}
        .glass-box {{
            background: rgba(30, 41, 59, 0.7); backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 24px; padding: 30px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
        }}
        .about-box-bg {{
            background-image: linear-gradient(135deg, rgba(15, 23, 42, 0.92), rgba(30, 41, 59, 0.88)), url('{bg_image_url}');
            background-size: cover; background-position: center;
        }}
        .about-box h3 {{ font-family: 'Space Grotesk', sans-serif; font-size: 24px; font-weight: 700; color: #38bdf8; margin-bottom: 16px; text-transform: uppercase; letter-spacing: 1px; }}
        .about-box p {{ font-size: 17px; line-height: 1.65; color: #cbd5e1; font-weight: 400; }}
        
        .info-card {{
            background: linear-gradient(135deg, rgba(56, 189, 248, 0.1), rgba(6, 214, 160, 0.05));
            border: 1px solid rgba(56, 189, 248, 0.2); border-radius: 20px; padding: 24px;
        }}
        .info-card h4 {{ font-family: 'Space Grotesk', sans-serif; font-size: 18px; font-weight: 700; color: #38bdf8; margin-bottom: 12px; }}
        .info-item {{ font-size: 16px; color: #e2e8f0; margin-bottom: 10px; display: flex; align-items: center; gap: 10px; font-weight: 500; }}
        
        .footer {{
            height: 65px; background: rgba(15, 23, 42, 0.9); border-top: 1px solid rgba(255, 255, 255, 0.1);
            color: #94a3b8; display: flex; align-items: center; justify-content: center; font-size: 20px; font-weight: 500;
        }}
    </style>
</head>
<body>
    <div class="bg-glow-1"></div>
    <div class="bg-glow-2"></div>
    <div class="screen-container">
        <div class="header">
            <div class="logo-container">{logo_html}</div>
            <div class="clock-container">
                <div class="clock-date">Sunday 26th July 2026</div>
                <div class="clock-time">8:12 PM</div>
            </div>
        </div>
        <div class="main-content">
            <div class="left-panel">
                <div class="section-title">Practitioner Availability</div>
                <div class="doctor-cards-grid">
                    {dark_cards_html}
                </div>
            </div>
            <div class="right-panel">
                <div class="glass-box about-box-bg">
                    <h3>About Our Practice</h3>
                    <p>{about_text}</p>
                </div>
                <div class="info-card">
                    <h4>Reception & Assistance</h4>
                    <div class="info-item">📌 Please check-in at reception upon arrival</div>
                    <div class="info-item">📞 Call reception for urgent appointments</div>
                    <div class="info-item">🌐 Book online anytime via EasyVisit</div>
                </div>
            </div>
        </div>
        <div class="footer">Thank you for your patience. Please see reception if you require any assistance.</div>
    </div>
</body>
</html>"""

# -----------------------------------------------------------------------------
# VARIANT 5: Minimalist Executive Healthcare Board (Split Layout)
# -----------------------------------------------------------------------------
TEMPLATE_V5 = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{practice_name} - Display Board V5 (Minimalist Executive)</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700;800&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Outfit', system-ui, -apple-system, sans-serif;
            width: 1920px; height: 1080px; overflow: hidden;
            background: #f8fafc; color: #0f172a;
        }}
        .screen-container {{ display: flex; flex-direction: column; width: 1920px; height: 1080px; }}
        .header {{
            height: 130px; background: #ffffff; padding: 0 60px;
            border-bottom: 2px solid #e2e8f0; display: flex; justify-content: space-between; align-items: center;
        }}
        .logo-container img {{ height: 85px; max-width: 500px; object-fit: contain; }}
        .clock-badge {{
            background: #0f172a; color: #ffffff; padding: 12px 28px; border-radius: 40px;
            text-align: right; box-shadow: 0 10px 20px rgba(15, 23, 42, 0.15);
        }}
        .clock-date {{ font-size: 16px; color: #94a3b8; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; }}
        .clock-time {{ font-size: 34px; color: #38bdf8; font-weight: 800; line-height: 1; margin-top: 2px; }}
        
        .main-content {{ display: flex; flex: 1; padding: 35px 60px; gap: 40px; }}
        .left-panel {{ flex: 1; display: flex; flex-direction: column; gap: 24px; }}
        .panel-heading {{
            font-size: 26px; font-weight: 800; color: #0f172a; text-transform: uppercase; letter-spacing: 1px;
            display: flex; justify-content: space-between; align-items: center;
        }}
        .panel-heading span {{ font-size: 16px; color: #0284c7; font-weight: 600; text-transform: none; letter-spacing: 0; }}
        
        .exec-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }}
        .exec-card {{
            background: #ffffff; border: 1px solid #e2e8f0; border-radius: 18px;
            padding: 16px 20px; display: flex; align-items: center; justify-content: space-between;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
        }}
        .exec-card.card-in {{ border-left: 6px solid #22c55e; }}
        .exec-card.card-out {{ border-left: 6px solid #ef4444; opacity: 0.85; background: #fafafa; }}
        .doc-left {{ display: flex; align-items: center; gap: 16px; }}
        .exec-avatar {{
            width: 60px; height: 60px; border-radius: 50%; object-fit: cover;
            border: 2px solid #0284c7; background: #f1f5f9; display: flex; align-items: center;
            justify-content: center; font-weight: 800; font-size: 20px; color: #0284c7; flex-shrink: 0;
        }}
        .doc-meta {{ display: flex; flex-direction: column; }}
        .exec-name {{ font-size: 20px; font-weight: 700; color: #0f172a; }}
        .exec-title {{ font-size: 13px; color: #64748b; font-weight: 500; margin-top: 2px; }}
        .exec-pill {{
            padding: 6px 16px; border-radius: 30px; font-size: 13px; font-weight: 800; letter-spacing: 0.5px;
        }}
        .exec-pill-in {{ background: #dcfce7; color: #15803d; }}
        .exec-pill-out {{ background: #fee2e2; color: #b91c1c; }}

        .right-panel {{ width: 540px; display: flex; flex-direction: column; gap: 24px; }}
        .about-executive-card {{
            background: linear-gradient(135deg, #0f172a, #1e293b); color: #ffffff;
            border-radius: 28px; padding: 36px; box-shadow: 0 20px 40px rgba(15, 23, 42, 0.2);
            position: relative; overflow: hidden;
        }}
        .about-executive-card h3 {{ font-size: 26px; font-weight: 800; color: #38bdf8; margin-bottom: 18px; text-transform: uppercase; letter-spacing: 1.5px; }}
        .about-executive-card p {{ font-size: 18px; line-height: 1.7; color: #cbd5e1; font-weight: 400; }}
        
        .services-card {{
            background: #ffffff; border: 1px solid #e2e8f0; border-radius: 24px; padding: 28px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
        }}
        .services-card h4 {{ font-size: 20px; font-weight: 800; color: #0f172a; margin-bottom: 16px; }}
        .services-list {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }}
        .service-item {{ font-size: 15px; font-weight: 600; color: #334155; display: flex; align-items: center; gap: 8px; }}
        .service-item::before {{ content: '•'; color: #0284c7; font-size: 20px; font-weight: 900; }}

        .footer {{
            height: 70px; background: #ffffff; border-top: 1px solid #e2e8f0; color: #475569;
            display: flex; align-items: center; justify-content: center; font-size: 21px; font-weight: 600;
        }}
    </style>
</head>
<body>
    <div class="screen-container">
        <div class="header">
            <div class="logo-container">{logo_html}</div>
            <div class="clock-badge">
                <div class="clock-date">Sunday 26th July 2026</div>
                <div class="clock-time">8:12 PM</div>
            </div>
        </div>
        <div class="main-content">
            <div class="left-panel">
                <div class="panel-heading">
                    Practitioner Status
                    <span>Live Availability</span>
                </div>
                <div class="exec-grid">
                    {exec_cards_html}
                </div>
            </div>
            <div class="right-panel">
                <div class="about-executive-card">
                    <h3>About Our Practice</h3>
                    <p>{about_text}</p>
                </div>
                <div class="services-card">
                    <h4>Clinical & Allied Health Services</h4>
                    <div class="services-list">
                        <div class="service-item">General Medicine</div>
                        <div class="service-item">Preventative Care</div>
                        <div class="service-item">Pathology Collection</div>
                        <div class="service-item">Physiotherapy</div>
                        <div class="service-item">Women's & Child Health</div>
                        <div class="service-item">Diabetes Education</div>
                    </div>
                </div>
            </div>
        </div>
        <div class="footer">Thank you for your patience. Please see reception if you require any assistance.</div>
    </div>
</body>
</html>"""

# -----------------------------------------------------------------------------
# VARIANT 6: Emerald Botanical Wellness Sanctuary (Warm Nature Theme)
# -----------------------------------------------------------------------------
TEMPLATE_V6 = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{practice_name} - Display Board V6 (Botanical Sanctuary)</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
            width: 1920px; height: 1080px; overflow: hidden;
            background: #f4f6f0; color: #1c3d2a;
        }}
        .screen-container {{ display: flex; flex-direction: column; width: 1920px; height: 1080px; }}
        .header {{
            height: 130px; background: #064e3b; padding: 0 60px;
            display: flex; justify-content: space-between; align-items: center; box-shadow: 0 10px 30px rgba(6, 78, 59, 0.2);
        }}
        .logo-container img {{ height: 85px; max-width: 500px; object-fit: contain; filter: brightness(1.1); }}
        .clock-box {{ text-align: right; color: #ecfdf5; }}
        .clock-date {{ font-size: 18px; color: #a7f3d0; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; }}
        .clock-time {{ font-family: 'Playfair Display', serif; font-size: 44px; color: #fef08a; font-weight: 700; margin-top: 2px; }}
        
        .main-content {{ display: flex; flex: 1; padding: 35px 60px; gap: 35px; }}
        .left-panel {{ flex: 1; display: flex; flex-direction: column; gap: 20px; }}
        .botanical-title {{
            font-family: 'Playfair Display', serif; font-size: 28px; font-weight: 700;
            color: #064e3b; letter-spacing: 0.5px; display: flex; align-items: center; gap: 12px;
        }}
        .botanical-title::before {{
            content: '🌿'; font-size: 24px;
        }}
        .botanical-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }}
        .bot-card {{
            background: #ffffff; border: 1px solid #d1fae5; border-radius: 28px;
            padding: 22px 18px; display: flex; flex-direction: column; align-items: center; text-align: center;
            box-shadow: 0 10px 25px rgba(6, 78, 59, 0.05);
        }}
        .bot-card.card-in {{ border-color: #34d399; background: #ffffff; }}
        .bot-card.card-out {{ border-color: #fca5a5; opacity: 0.85; background: #fff5f5; }}
        .bot-avatar-ring {{
            width: 86px; height: 86px; border-radius: 50%; padding: 4px; margin-bottom: 12px;
            background: linear-gradient(135deg, #059669, #10b981);
        }}
        .bot-avatar-img {{
            width: 100%; height: 100%; border-radius: 50%; object-fit: cover;
            background: #ecfdf5; display: flex; align-items: center; justify-content: center;
            font-size: 24px; font-weight: 700; color: #064e3b; border: 2px solid #ffffff;
        }}
        .bot-name {{ font-size: 20px; font-weight: 700; color: #064e3b; margin-bottom: 4px; }}
        .bot-title {{ font-size: 13px; color: #047857; font-weight: 500; margin-bottom: 12px; min-height: 20px; }}
        .bot-pill {{
            padding: 6px 18px; border-radius: 30px; font-size: 13px; font-weight: 700; letter-spacing: 0.5px;
        }}
        .bot-pill-in {{ background: #ecfdf5; color: #047857; border: 1px solid #a7f3d0; }}
        .bot-pill-out {{ background: #fee2e2; color: #b91c1c; border: 1px solid #fca5a5; }}

        .right-panel {{ width: 520px; display: flex; flex-direction: column; gap: 24px; }}
        .botanical-about-card {{
            background: #064e3b; color: #ecfdf5; border-radius: 30px; padding: 36px;
            box-shadow: 0 15px 35px rgba(6, 78, 59, 0.2); position: relative; overflow: hidden;
        }}
        .botanical-about-card h3 {{ font-family: 'Playfair Display', serif; font-size: 28px; font-weight: 700; color: #fef08a; margin-bottom: 16px; }}
        .botanical-about-card p {{ font-size: 18px; line-height: 1.7; color: #d1fae5; font-weight: 400; }}
        
        .botanical-info-card {{
            background: #ffffff; border: 1px solid #d1fae5; border-radius: 24px; padding: 28px;
            box-shadow: 0 10px 25px rgba(6, 78, 59, 0.05);
        }}
        .botanical-info-card h4 {{ font-family: 'Playfair Display', serif; font-size: 22px; font-weight: 700; color: #064e3b; margin-bottom: 14px; }}
        .bot-info-item {{ font-size: 16px; color: #047857; margin-bottom: 10px; display: flex; align-items: center; gap: 10px; font-weight: 600; }}

        .footer {{
            height: 70px; background: #064e3b; color: #a7f3d0;
            display: flex; align-items: center; justify-content: center; font-size: 21px; font-weight: 600;
        }}
    </style>
</head>
<body>
    <div class="screen-container">
        <div class="header">
            <div class="logo-container">{logo_html}</div>
            <div class="clock-box">
                <div class="clock-date">Sunday 26th July 2026</div>
                <div class="clock-time">8:12 PM</div>
            </div>
        </div>
        <div class="main-content">
            <div class="left-panel">
                <div class="botanical-title">Healing Practitioner Directory</div>
                <div class="botanical-grid">
                    {botanical_cards_html}
                </div>
            </div>
            <div class="right-panel">
                <div class="botanical-about-card">
                    <h3>About Our Sanctuary</h3>
                    <p>{about_text}</p>
                </div>
                <div class="botanical-info-card">
                    <h4>Reception & Patient Care</h4>
                    <div class="bot-info-item">🌿 Please present to reception upon arrival</div>
                    <div class="bot-info-item">📞 Urgent consultations: Contact reception desk</div>
                    <div class="bot-info-item">🌱 Online bookings open 24/7 via website</div>
                </div>
            </div>
        </div>
        <div class="footer">Thank you for your patience. Please see reception if you require any assistance.</div>
    </div>
</body>
</html>"""

# -----------------------------------------------------------------------------
# VARIANT 7: Nordic Swiss High-Contrast Slate (Bold Grid Typography)
# -----------------------------------------------------------------------------
TEMPLATE_V7 = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{practice_name} - Display Board V7 (Nordic Swiss Slate)</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600;700;800&family=Inter:wght@400;500;600;700;800&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            width: 1920px; height: 1080px; overflow: hidden;
            background: #0f172a; color: #ffffff;
        }}
        .screen-container {{ display: flex; flex-direction: column; width: 1920px; height: 1080px; }}
        .header {{
            height: 130px; background: #ffffff; color: #0f172a; padding: 0 60px;
            display: flex; justify-content: space-between; align-items: center;
        }}
        .logo-container img {{ height: 85px; max-width: 500px; object-fit: contain; }}
        .swiss-time-pill {{
            background: #0284c7; color: #ffffff; padding: 12px 30px; border-radius: 40px;
            font-family: 'Space Grotesk', sans-serif; font-size: 36px; font-weight: 800;
        }}
        
        .main-content {{ display: flex; flex: 1; padding: 35px 60px; gap: 40px; }}
        .left-panel {{ flex: 1; display: flex; flex-direction: column; gap: 20px; }}
        
        .swiss-banner {{
            background: linear-gradient(135deg, #1e293b, #334155); border-radius: 20px;
            padding: 20px 28px; display: flex; justify-content: space-between; align-items: center;
            border: 1px solid #475569;
        }}
        .swiss-banner-title {{ font-family: 'Space Grotesk', sans-serif; font-size: 26px; font-weight: 800; color: #38bdf8; text-transform: uppercase; letter-spacing: 1.5px; }}
        .swiss-counter {{ background: #0ea5e9; color: #ffffff; padding: 6px 18px; border-radius: 30px; font-size: 15px; font-weight: 800; letter-spacing: 0.5px; }}
        
        .swiss-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }}
        .swiss-card {{
            background: #ffffff; color: #0f172a; border-radius: 20px; padding: 18px 22px;
            display: flex; align-items: center; justify-content: space-between;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
        }}
        .swiss-card.card-in {{ border-left: 8px solid #10b981; }}
        .swiss-card.card-out {{ border-left: 8px solid #ef4444; opacity: 0.85; background: #f8fafc; }}
        .swiss-doc-left {{ display: flex; align-items: center; gap: 16px; }}
        .swiss-avatar {{
            width: 62px; height: 62px; border-radius: 50%; object-fit: cover;
            border: 2px solid #0ea5e9; background: #e2e8f0; display: flex; align-items: center;
            justify-content: center; font-weight: 800; font-size: 22px; color: #0ea5e9; flex-shrink: 0;
        }}
        .swiss-doc-meta {{ display: flex; flex-direction: column; }}
        .swiss-doc-name {{ font-size: 21px; font-weight: 800; color: #0f172a; }}
        .swiss-doc-title {{ font-size: 13px; color: #64748b; font-weight: 600; margin-top: 2px; }}
        .swiss-pill {{
            padding: 8px 18px; border-radius: 30px; font-size: 13px; font-weight: 800; letter-spacing: 0.5px;
        }}
        .swiss-pill-in {{ background: #dcfce7; color: #047857; }}
        .swiss-pill-out {{ background: #fee2e2; color: #b91c1c; }}

        .right-panel {{ width: 540px; display: flex; flex-direction: column; gap: 24px; }}
        .swiss-about-card {{
            background: #ffffff; color: #0f172a; border-radius: 24px; padding: 36px;
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2); border-top: 8px solid #0ea5e9;
        }}
        .swiss-about-card h3 {{ font-family: 'Space Grotesk', sans-serif; font-size: 26px; font-weight: 800; color: #0284c7; margin-bottom: 16px; text-transform: uppercase; letter-spacing: 1px; }}
        .swiss-about-card p {{ font-size: 18px; line-height: 1.7; color: #334155; font-weight: 400; }}
        
        .swiss-info-card {{
            background: #1e293b; border: 1px solid #334155; border-radius: 24px; padding: 28px;
        }}
        .swiss-info-card h4 {{ font-family: 'Space Grotesk', sans-serif; font-size: 20px; font-weight: 800; color: #38bdf8; margin-bottom: 14px; text-transform: uppercase; }}
        .swiss-info-item {{ font-size: 16px; color: #e2e8f0; margin-bottom: 10px; display: flex; align-items: center; gap: 10px; font-weight: 500; }}

        .footer {{
            height: 70px; background: #0284c7; color: #ffffff;
            display: flex; align-items: center; justify-content: center; font-size: 22px; font-weight: 700;
        }}
    </style>
</head>
<body>
    <div class="screen-container">
        <div class="header">
            <div class="logo-container">{logo_html}</div>
            <div class="swiss-time-pill">8:12 PM</div>
        </div>
        <div class="main-content">
            <div class="left-panel">
                <div class="swiss-banner">
                    <div class="swiss-banner-title">Practitioner Availability Directory</div>
                    <div class="swiss-counter">11 REGISTERED</div>
                </div>
                <div class="swiss-grid">
                    {swiss_cards_html}
                </div>
            </div>
            <div class="right-panel">
                <div class="swiss-about-card">
                    <h3>About Our Practice</h3>
                    <p>{about_text}</p>
                </div>
                <div class="swiss-info-card">
                    <h4>Reception & Check-In Guide</h4>
                    <div class="swiss-info-item">📌 Please check-in at reception counter upon arrival</div>
                    <div class="swiss-info-item">📞 Urgent appointments: Contact reception team</div>
                    <div class="swiss-info-item">🌐 Book online 24/7 via EasyVisit portal</div>
                </div>
            </div>
        </div>
        <div class="footer">Thank you for your patience. Please see reception if you require any assistance.</div>
    </div>
</body>
</html>"""

# VARIANT 8: Appointment Status Board (Light Blue – Doctor Wait Times)
TEMPLATE_V8 = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{practice_name} - Display Board V8 (Appointment Status)</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            width: 1920px; height: 1080px; overflow: hidden;
            background: #dde8f3; color: #1a3a6b;
        }}
        /* ── HEADER ── */
        .appt-header {{
            height: 110px; background: #ffffff;
            display: flex; align-items: center; justify-content: space-between;
            padding: 0 60px; border-bottom: 3px solid #c8d8ea;
        }}
        .appt-header-left {{ display: flex; align-items: center; gap: 30px; }}
        .appt-header-left img {{ height: 70px; max-width: 160px; object-fit: contain; }}
        .appt-welcome {{ display: flex; flex-direction: column; }}
        .appt-welcome-top {{ font-size: 22px; color: #4a6fa5; font-weight: 500; }}
        .appt-welcome-name {{ font-size: 40px; font-weight: 800; color: #1a3a6b; line-height: 1.1; }}
        .appt-time-block {{ text-align: right; }}
        .appt-time {{ font-size: 54px; font-weight: 800; color: #1a3a6b; line-height: 1; }}
        .appt-date {{ font-size: 20px; color: #4a6fa5; font-weight: 500; margin-top: 4px; }}
        /* ── MAIN ── */
        .appt-main {{
            display: flex; gap: 28px; padding: 28px 50px; height: 840px;
        }}
        /* ── LEFT: NOW SEEING ── */
        .appt-now-seeing {{
            width: 430px; background: #1a3a6b; border-radius: 20px;
            display: flex; flex-direction: column; align-items: center;
            justify-content: center; color: #ffffff; text-align: center;
            padding: 40px 30px; flex-shrink: 0;
        }}
        .appt-now-label {{ font-size: 22px; font-weight: 700; letter-spacing: 2px; text-transform: uppercase; opacity: 0.85; }}
        .appt-appt-word {{ font-size: 32px; font-weight: 800; text-transform: uppercase; margin-top: 18px; letter-spacing: 1px; }}
        .appt-number {{ font-size: 140px; font-weight: 900; color: #8dc63f; line-height: 1; margin: 8px 0; }}
        .appt-proceed {{ font-size: 24px; font-weight: 500; opacity: 0.9; margin-top: 14px; }}
        .appt-room-row {{ display: flex; align-items: center; justify-content: center; gap: 16px; margin-top: 10px; }}
        .appt-room {{ font-size: 44px; font-weight: 800; }}
        .appt-arrow {{
            width: 60px; height: 60px; border: 3px solid #ffffff; border-radius: 50%;
            display: flex; align-items: center; justify-content: center;
            font-size: 30px; color: #ffffff;
        }}
        /* ── RIGHT: DOCTOR STATUS ── */
        .appt-right {{ flex: 1; display: flex; flex-direction: column; gap: 20px; }}
        .appt-status-card {{
            background: #ffffff; border-radius: 18px; overflow: hidden;
            box-shadow: 0 4px 20px rgba(26,58,107,0.12); flex: 1;
        }}
        .appt-status-header {{
            background: #1a3a6b; color: #ffffff;
            font-size: 26px; font-weight: 800; padding: 18px 30px;
            letter-spacing: 1px; text-transform: uppercase;
        }}
        .appt-status-body {{ padding: 10px 0; }}
        .appt-status-row {{
            display: flex; align-items: center; padding: 18px 30px;
            border-bottom: 1px solid #e8f0f7; gap: 0;
        }}
        .appt-status-row:last-child {{ border-bottom: none; }}
        .appt-doc-info {{ flex: 1; }}
        .appt-doc-name {{ font-size: 26px; font-weight: 700; color: #1a3a6b; }}
        .appt-doc-room {{ font-size: 16px; color: #6b8cb0; font-weight: 500; margin-top: 2px; }}
        .appt-status-label {{ width: 220px; font-size: 22px; font-weight: 700; text-align: center; }}
        .appt-status-seeing {{ color: #2e7d32; }}
        .appt-status-late {{ color: #e07800; }}
        .appt-status-unavail {{ color: #9e9e9e; }}
        .appt-wait-block {{ width: 150px; text-align: right; display: flex; align-items: baseline; justify-content: flex-end; gap: 4px; }}
        .appt-wait-tilde {{ font-size: 22px; color: #1a3a6b; font-weight: 600; }}
        .appt-wait-num {{ font-size: 40px; font-weight: 800; color: #1a3a6b; line-height: 1; }}
        .appt-wait-unit {{ font-size: 14px; color: #6b8cb0; font-weight: 600; line-height: 1.1; text-align: left; }}
        /* ── BOTTOM INFO STRIP ── */
        .appt-info-strip {{
            display: grid; grid-template-columns: repeat(3, 1fr); gap: 0;
            background: #edf3fa; border-radius: 16px; overflow: hidden;
            border: 1px solid #c8d8ea;
        }}
        .appt-info-block {{
            display: flex; align-items: center; gap: 20px; padding: 22px 28px;
            border-right: 1px solid #c8d8ea;
        }}
        .appt-info-block:last-child {{ border-right: none; }}
        .appt-info-icon {{ font-size: 36px; flex-shrink: 0; }}
        .appt-info-text {{ }}
        .appt-info-title {{ font-size: 15px; font-weight: 800; text-transform: uppercase; color: #1a3a6b; letter-spacing: 0.8px; }}
        .appt-info-desc {{ font-size: 15px; color: #4a6fa5; font-weight: 500; margin-top: 3px; line-height: 1.4; }}
        /* ── FOOTER TICKER ── */
        .appt-footer {{
            height: 58px; background: #1a3a6b; color: #ffffff;
            display: flex; align-items: center; justify-content: center;
            font-size: 20px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase;
            position: absolute; bottom: 0; width: 1920px;
        }}
        .appt-ticker-text {{ display: flex; gap: 60px; align-items: center; }}
        .appt-ticker-dot {{ color: #8dc63f; font-size: 14px; }}
    </style>
</head>
<body>
    <div style="position:relative; width:1920px; height:1080px; display:flex; flex-direction:column;">
        <!-- HEADER -->
        <div class="appt-header">
            <div class="appt-header-left">
                {logo_html}
                <div class="appt-welcome">
                    <div class="appt-welcome-top">Welcome to</div>
                    <div class="appt-welcome-name">{practice_name}</div>
                </div>
            </div>
            <div class="appt-time-block">
                <div class="appt-time">{current_time}</div>
                <div class="appt-date">{current_date}</div>
            </div>
        </div>
        <!-- MAIN -->
        <div class="appt-main">
            <!-- LEFT: NOW SEEING -->
            <div class="appt-now-seeing">
                <div class="appt-now-label">Now Seeing</div>
                <div class="appt-appt-word">Appointment</div>
                <div class="appt-number">{appt_number}</div>
                <div class="appt-proceed">Please proceed to</div>
                <div class="appt-room-row">
                    <div class="appt-room">Room {appt_room}</div>
                    <div class="appt-arrow">&#8594;</div>
                </div>
            </div>
            <!-- RIGHT -->
            <div class="appt-right">
                <!-- DOCTOR STATUS TABLE -->
                <div class="appt-status-card">
                    <div class="appt-status-header">Doctor Status</div>
                    <div class="appt-status-body">
                        {status_rows_html}
                    </div>
                </div>
                <!-- INFO STRIP -->
                <div class="appt-info-strip">
                    <div class="appt-info-block">
                        <div class="appt-info-icon">🔔</div>
                        <div class="appt-info-text">
                            <div class="appt-info-title">Appointment Reminder</div>
                            <div class="appt-info-desc">If you have an appointment please see reception.</div>
                        </div>
                    </div>
                    <div class="appt-info-block">
                        <div class="appt-info-icon">👥</div>
                        <div class="appt-info-text">
                            <div class="appt-info-title">Please Update Reception</div>
                            <div class="appt-info-desc">If your personal or Medicare details have changed.</div>
                        </div>
                    </div>
                    <div class="appt-info-block">
                        <div class="appt-info-icon">🕐</div>
                        <div class="appt-info-text">
                            <div class="appt-info-title">Thank You</div>
                            <div class="appt-info-desc">Thank you for your patience. Your doctor will be with you shortly.</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        <!-- FOOTER TICKER -->
        <div class="appt-footer">
            <div class="appt-ticker-text">
                <span>{ticker_msg_1}</span>
                <span class="appt-ticker-dot">●</span>
                <span>{ticker_msg_2}</span>
            </div>
        </div>
    </div>
</body>
</html>"""

def scrape_doctor_profiles(playwright_inst, base_url):
    exec_path = DEFAULT_EDGE_PATH if os.path.exists(DEFAULT_EDGE_PATH) else None
    browser = playwright_inst.chromium.launch(executable_path=exec_path) if exec_path else playwright_inst.chromium.launch()
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        extra_http_headers={"Accept-Language": "en-US,en;q=0.9"}
    )
    page = context.new_page()
    page.goto(base_url, wait_until='domcontentloaded')
    page.wait_for_timeout(3000)
    
    # Trigger image lazy loading
    for y in range(0, 5000, 500):
        page.evaluate(f'window.scrollTo(0, {y})')
        page.wait_for_timeout(150)
        
    html_content = page.content()
    
    # Extract Practice Title
    title_match = re.search(r'<title>(.*?)</title>', html_content, re.IGNORECASE)
    practice_name = "Medical Centre"
    if title_match:
        raw_title = title_match.group(1)
        practice_name = raw_title.split('|')[0].replace('Our Doctors', '').replace('Our Team', '').replace('-', '').strip()
        if not practice_name or "403 Forbidden" in practice_name:
            practice_name = "Medical Centre"

    # Logo Extraction
    logo_url = None
    logo_patterns = [
        r'<img[^>]+src=["\']([^"\']*(?:logo|brand|InterHealthLogo)[^"\']*)["\']',
        r'<img[^>]+id=["\'][^"\']*logo[^"\']*["\'][^>]+src=["\']([^"\']+)["\']',
        r'<img[^>]+alt=["\'][^"\']*logo[^"\']*["\'][^>]+src=["\']([^"\']+)["\']',
        r'<header.*?>.*?<img[^>]+src=["\']([^"\']+)["\']',
        r'<img[^>]+src=["\']([^"\']+\.svg)["\']'
    ]
    for pat in logo_patterns:
        m = re.search(pat, html_content, re.IGNORECASE | re.DOTALL)
        if m:
            logo_url = urllib.parse.urljoin(base_url, m.group(1))
            break

    # About Text Extraction directly from target website
    about_text = page.evaluate("""() => {
        let paragraphs = Array.from(document.querySelectorAll('p, div[class*="about"], section[class*="about"]'));
        for (let p of paragraphs) {
            let txt = p.innerText ? p.innerText.trim() : '';
            if (txt.includes('Created with Snap')) continue;
            if (txt.length > 70 && (
                txt.toLowerCase().includes('garfield medical centre aims') ||
                txt.toLowerCase().includes('aim is to provide') ||
                txt.toLowerCase().includes('trusted medical care') ||
                txt.toLowerCase().includes('independent doctors') ||
                txt.toLowerCase().includes('comprehensive level of medical care') ||
                txt.toLowerCase().includes('patient-focused') ||
                txt.toLowerCase().includes('welcome to') ||
                txt.toLowerCase().includes('general practice') ||
                txt.toLowerCase().includes('experienced team')
            )) {
                return txt.replace(/\\s+/g, ' ');
            }
        }
        return null;
    }""")

    if not about_text:
        p_matches = re.findall(r'<p[^>]*>(.*?)</p>', html_content, re.IGNORECASE | re.DOTALL)
        for p in p_matches:
            clean_p = re.sub(r'<[^>]+>', '', p).strip()
            if "Created with Snap" in clean_p: continue
            if len(clean_p) > 60:
                about_text = clean_p
                break

    if not about_text:
        about_text = f"At {practice_name}, our aim is to provide all patients with a professional and comprehensive level of medical care. Our experienced team of independent GPs and healthcare specialists offer a complete range of general practice and preventative medical services."

    # Background Image Extraction
    bg_image_url = DEFAULT_BG_IMAGE
    bg_match = re.search(r'<img[^>]+src=["\']([^"\']*(?:hero|banner|background|clinic|building)[^"\']*)["\']', html_content, re.IGNORECASE)
    if bg_match:
        bg_image_url = urllib.parse.urljoin(base_url, bg_match.group(1))

    # Doctor Extraction with robust name formatting & team container pairing
    doctors = page.evaluate("""() => {
        let results = [];
        let drEls = Array.from(document.querySelectorAll('a, p, span, h1, h2, h3, h4, h5, div')).filter(n => {
            let t = n.innerText ? n.innerText.trim() : '';
            return /^dr\\s+[a-z]+/i.test(t) && t.length < 50 && n.children.length === 0;
        });
        
        let seen = new Set();
        drEls.forEach(el => {
            let raw_name = el.innerText.trim();
            let name_clean = raw_name.replace(/\\bDR\\b/g, 'Dr').replace(/\\bMBBS\\b.*$/i, '').trim();
            if (!name_clean.toLowerCase().startsWith('dr ')) {
                name_clean = 'Dr ' + name_clean;
            }
            // Proper case formatting
            name_clean = name_clean.replace(/\\w\\S*/g, (w) => w.charAt(0).toUpperCase() + w.substr(1).toLowerCase());
            
            if (seen.has(name_clean.toLowerCase())) return;
            seen.add(name_clean.toLowerCase());
            
            let title = 'General Practitioner';
            let parent = el.closest('div, article, li, section');
            if (parent) {
                let p = parent.querySelector('p');
                if (p && p.innerText.trim() && p.innerText.trim().toLowerCase() !== raw_name.toLowerCase()) {
                    title = p.innerText.trim();
                }
            }
            
            let photo = null;
            if (parent) {
                let img = parent.querySelector('img');
                if (img && img.src && !img.src.includes('logo') && !img.src.includes('accreditation') && !img.src.includes('sign')) {
                    photo = img.src;
                }
            }
            
            // Wix container fallback
            if (!photo && parent) {
                let comp = parent.closest('[id^="comp-"], [data-mesh-id], div');
                if (comp) {
                    let wixImg = comp.querySelector('img[src*="wixstatic.com/media"]');
                    if (wixImg && wixImg.src && !wixImg.src.includes('FooterFlags') && !wixImg.src.includes('Logo')) {
                        photo = wixImg.src;
                    }
                }
            }

            // CSS background-image fallback (WordPress/HealthFlex theme team cards)
            // Doctor photos stored as style="background-image: url(...)" on anchor tags
            if (!photo) {
                let teamCard = el.closest('.team_member, [class*="team"], [class*="member"], [class*="staff"], article, li');
                if (!teamCard) teamCard = parent;
                if (teamCard) {
                    // Check anchor tags with inline background-image style
                    let anchors = teamCard.querySelectorAll('a[style*="background-image"]');
                    if (anchors.length > 0) {
                        let styleVal = anchors[0].style.backgroundImage || '';
                        let urlMatch = styleVal.match(/url\(['"]?([^'"\)]+)['"]?\)/);
                        if (urlMatch && urlMatch[1]) {
                            photo = urlMatch[1];
                        }
                    }
                    // Also check computed background-image on figure elements
                    if (!photo) {
                        let figures = teamCard.querySelectorAll('.figure, [class*="figure"], [class*="photo"]');
                        figures.forEach(fig => {
                            if (!photo) {
                                let inlineStyle = fig.getAttribute('style') || '';
                                let urlMatch = inlineStyle.match(/background-image:\s*url\(['"]?([^'"\)]+)['"]?\)/);
                                if (urlMatch && urlMatch[1]) photo = urlMatch[1];
                            }
                        });
                    }
                }
            }

            results.push({ name: name_clean, image_url: photo, title: title });
        });
        return results;
    }""")

    # CSS background-image fallback: scrape team member cards directly by pairing
    # background-image anchors with nearby h4/h3 doctor name headings
    # This handles WordPress/HealthFlex themes where photos are in CSS background, not <img>
    if not doctors or all(d['image_url'] is None for d in doctors):
        print("  [Fallback] No img-based photos found. Trying CSS background-image scrape...")
        css_bg_doctors = page.evaluate("""() => {
            let results = [];
            // Find all team member cards with background-image on anchor + doctor name heading
            let cards = document.querySelectorAll('.team_member, [class*="team-member"], [class*="team_member"]');
            if (cards.length === 0) {
                // Broader fallback: find anchors with background-image near a heading with 'Dr'
                cards = document.querySelectorAll('div, article, li');
            }
            let seen = new Set();
            cards.forEach(card => {
                let nameEl = card.querySelector('h1, h2, h3, h4, h5, strong');
                if (!nameEl) return;
                let name = nameEl.innerText ? nameEl.innerText.trim() : '';
                if (!/^dr\\s+/i.test(name)) return;
                if (seen.has(name.toLowerCase())) return;
                seen.add(name.toLowerCase());

                // Proper case
                name = name.replace(/\\w\\S*/g, w => w.charAt(0).toUpperCase() + w.substr(1).toLowerCase());
                if (!name.toLowerCase().startsWith('dr ')) name = 'Dr ' + name;

                let title = 'General Practitioner';
                let pEl = card.querySelector('p');
                if (pEl && pEl.innerText.trim()) title = pEl.innerText.trim();

                // Extract background-image from anchor with inline style
                let photo = null;
                let anchors = card.querySelectorAll('a[style*="background-image"], a[style*="background"]');
                if (anchors.length > 0) {
                    let styleVal = anchors[0].getAttribute('style') || '';
                    let urlMatch = styleVal.match(/background-image:\s*url\(['"]?([^'"\)]+)['"]?\)/);
                    if (urlMatch) photo = urlMatch[1];
                }

                results.push({ name, image_url: photo, title });
            });
            return results;
        }""")
        if css_bg_doctors:
            print(f"  [Fallback] Found {len(css_bg_doctors)} doctors via CSS background-image scrape.")
            # Merge: update existing doctors with found photos, or use css_bg_doctors if empty
            if doctors:
                name_to_photo = {d['name'].lower(): d['image_url'] for d in css_bg_doctors}
                for d in doctors:
                    if not d['image_url']:
                        matched = name_to_photo.get(d['name'].lower())
                        if matched:
                            d['image_url'] = matched
                            print(f"  [Fallback] Matched photo for {d['name']}: {matched}")
            else:
                doctors = css_bg_doctors
                for d in doctors:
                    print(f"  [CSS-BG] {d['name']}: {d['image_url']}")

    # Apply Direct Image Overrides if available
    for d in doctors:
        name = d['name']
        if name in DIRECT_IMAGE_MAP:
            d['image_url'] = DIRECT_IMAGE_MAP[name]
        else:
            for map_name, map_url in DIRECT_IMAGE_MAP.items():
                if map_name in name or name in map_name:
                    d['image_url'] = map_url
                    break

    browser.close()
    
    default_services = [
        "Pathology Collection", "Clinical Diagnostic Labs",
        "Physiotherapy Services", "Cardiology & Sleep Clinic",
        "Diabetes Education", "Travel Health & Vaccines",
        "Podiatry & Foot Care", "Dietetics & Nutrition"
    ]

    return {
        'practice_name': practice_name or "Medical Centre",
        'logo_url': logo_url,
        'about_text': about_text,
        'bg_image_url': bg_image_url,
        'doctors': doctors,
        'services': default_services
    }

def get_initials(name):
    clean = name.replace('Dr', '').strip()
    parts = clean.split()
    if len(parts) >= 2:
        return f"{parts[0][0]}{parts[-1][0]}".upper()
    elif len(parts) == 1:
        return parts[0][:2].upper()
    return "DR"

def render_v1_row(name, is_in):
    status_cls = "status-in" if is_in else "status-out"
    status_text = "IN" if is_in else "OUT"
    return f"""
    <div class="row-item">
        <span class="name-text">{name}</span>
        <span class="status-badge {status_cls}">{status_text}</span>
    </div>
    """

def render_v2_row(doc, is_in):
    name = doc['name']
    img_url = doc['image_url']
    title = doc['title'] if len(doc['title']) < 35 else "General Practitioner"
    status_cls = "status-in" if is_in else "status-out"
    status_text = "IN" if is_in else "OUT"
    
    if img_url:
        avatar_html = f'<img src="{img_url}" class="doc-avatar" alt="{name}">'
    else:
        initials = get_initials(name)
        avatar_html = f'<div class="doc-avatar">{initials}</div>'

    return f"""
    <div class="row-item">
        <div class="doc-left">
            {avatar_html}
            <div class="doc-info">
                <span class="name-text">{name}</span>
                <span class="specialty-text">{title}</span>
            </div>
        </div>
        <span class="status-badge {status_cls}">{status_text}</span>
    </div>
    """

def render_v2_service_row(service_name, is_in):
    status_cls = "status-in" if is_in else "status-out"
    status_text = "IN" if is_in else "OUT"
    icon_svg = get_service_icon_svg(service_name)
    
    return f"""
    <div class="row-item">
        <div class="service-left">
            <div class="service-icon-box">{icon_svg}</div>
            <span class="service-text">{service_name}</span>
        </div>
        <span class="status-badge {status_cls}">{status_text}</span>
    </div>
    """

def render_v3_card(doc, is_in):
    name = doc['name']
    img_url = doc['image_url']
    title = doc['title'] if len(doc['title']) < 30 else "General Practitioner"
    
    card_cls = "card-in" if is_in else "card-out"
    ring_cls = "ring-in" if is_in else "ring-out"
    pill_cls = "pill-in" if is_in else "pill-out"
    dot_cls = "dot-in" if is_in else "dot-out"
    status_text = "AVAILABLE IN" if is_in else "OFF DUTY OUT"

    if img_url:
        avatar_html = f'<img src="{img_url}" class="avatar-img" alt="{name}">'
    else:
        initials = get_initials(name)
        avatar_html = f'<div class="avatar-img">{initials}</div>'

    return f"""
    <div class="doc-card {card_cls}">
        <div class="avatar-ring {ring_cls}">
            {avatar_html}
        </div>
        <div class="doc-name">{name}</div>
        <div class="doc-title">{title}</div>
        <div class="status-pill {pill_cls}">
            <span class="dot {dot_cls}"></span>
            {status_text}
        </div>
    </div>
    """

def render_v5_card(doc, is_in):
    name = doc['name']
    img_url = doc['image_url']
    title = doc['title'] if len(doc['title']) < 30 else "General Practitioner"
    
    card_cls = "card-in" if is_in else "card-out"
    pill_cls = "exec-pill-in" if is_in else "exec-pill-out"
    status_text = "IN CLINIC" if is_in else "OFF DUTY"

    if img_url:
        avatar_html = f'<img src="{img_url}" class="exec-avatar" alt="{name}">'
    else:
        initials = get_initials(name)
        avatar_html = f'<div class="exec-avatar">{initials}</div>'

    return f"""
    <div class="exec-card {card_cls}">
        <div class="doc-left">
            {avatar_html}
            <div class="doc-meta">
                <div class="exec-name">{name}</div>
                <div class="exec-title">{title}</div>
            </div>
        </div>
        <div class="exec-pill {pill_cls}">{status_text}</div>
    </div>
    """

def render_v6_card(doc, is_in):
    name = doc['name']
    img_url = doc['image_url']
    title = doc['title'] if len(doc['title']) < 30 else "General Practitioner"
    
    card_cls = "card-in" if is_in else "card-out"
    pill_cls = "bot-pill-in" if is_in else "bot-pill-out"
    status_text = "PRESENT IN" if is_in else "OFF DUTY"

    if img_url:
        avatar_html = f'<img src="{img_url}" class="bot-avatar-img" alt="{name}">'
    else:
        initials = get_initials(name)
        avatar_html = f'<div class="bot-avatar-img">{initials}</div>'

    return f"""
    <div class="bot-card {card_cls}">
        <div class="bot-avatar-ring">
            {avatar_html}
        </div>
        <div class="bot-name">{name}</div>
        <div class="bot-title">{title}</div>
        <div class="bot-pill {pill_cls}">{status_text}</div>
    </div>
    """

def render_v7_card(doc, is_in):
    name = doc['name']
    img_url = doc['image_url']
    title = doc['title'] if len(doc['title']) < 30 else "General Practitioner"
    
    card_cls = "card-in" if is_in else "card-out"
    pill_cls = "swiss-pill-in" if is_in else "swiss-pill-out"
    status_text = "IN CLINIC" if is_in else "OFF DUTY"

    if img_url:
        avatar_html = f'<img src="{img_url}" class="swiss-avatar" alt="{name}">'
    else:
        initials = get_initials(name)
        avatar_html = f'<div class="swiss-avatar">{initials}</div>'

    return f"""
    <div class="swiss-card {card_cls}">
        <div class="swiss-doc-left">
            {avatar_html}
            <div class="swiss-doc-meta">
                <div class="swiss-doc-name">{name}</div>
                <div class="swiss-doc-title">{title}</div>
            </div>
        </div>
        <div class="swiss-pill {pill_cls}">{status_text}</div>
    </div>
    """

def render_v8_status_row(doc, status, wait_min, room_num):
    """Render a single doctor status row for Variant 8 (Appointment Status Board)."""
    name = doc['name']
    if status == 'seeing':
        status_html = '<span class="appt-status-label appt-status-seeing">Seeing Patients</span>'
    elif status == 'late':
        status_html = '<span class="appt-status-label appt-status-late">Running Late</span>'
    else:
        status_html = '<span class="appt-status-label appt-status-unavail">Not Available</span>'
    return f"""
    <div class="appt-status-row">
        <div class="appt-doc-info">
            <div class="appt-doc-name">{name}</div>
            <div class="appt-doc-room">Room {room_num}</div>
        </div>
        {status_html}
        <div class="appt-wait-block">
            <span class="appt-wait-tilde">~</span>
            <span class="appt-wait-num">{wait_min}</span>
            <span class="appt-wait-unit">min<br>wait</span>
        </div>
    </div>"""

def render_screenshot(playwright_inst, html_path, png_path):
    exec_path = DEFAULT_EDGE_PATH if os.path.exists(DEFAULT_EDGE_PATH) else None
    browser = playwright_inst.chromium.launch(executable_path=exec_path) if exec_path else playwright_inst.chromium.launch()
    page = browser.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto(f"file:///{os.path.abspath(html_path)}")
    page.wait_for_timeout(1000)
    page.screenshot(path=png_path, full_page=True)
    browser.close()

def find_ad_image_url(output_dir):
    ad_files = glob.glob(os.path.join(output_dir, "variant3_ad_banner*.jpg")) + glob.glob(os.path.join(output_dir, "variant3_ad_banner*.png"))
    if ad_files:
        return ad_files[0]
    return "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?q=80&w=800&auto=format&fit=crop"

def main():
    parser = argparse.ArgumentParser(description="Generate 7 Display Board Variants for a Medical Centre")
    parser.add_argument("--url", required=True, help="Website URL for the medical centre doctors page")
    parser.add_argument("--output-dir", default=".", help="Output directory for generated files")
    
    args = parser.parse_args()
    os.makedirs(args.output_dir, exist_ok=True)
    
    ad_image_url = find_ad_image_url(args.output_dir)
    print(f"Using Advertisement Image for Variant 3: {ad_image_url}")
    
    print(f"Fetching medical centre data from: {args.url}")
    with sync_playwright() as p:
        data = scrape_doctor_profiles(p, args.url)
        
        doctors = data['doctors']
        print(f"Found {len(doctors)} doctors with strict profile details.")
        for d in doctors:
            print(f"  - {d['name']}: {d['image_url']}")
            
        print(f"Extracted Logo URL: {data['logo_url']}")
        print(f"Extracted About text: {data['about_text'][:80]}...")
        
        # Logo HTML
        if data['logo_url']:
            logo_html = f'<img src="{data["logo_url"]}" alt="{data["practice_name"]} Logo">'
        else:
            logo_html = f'<h1 style="color:#195c9e; font-size:32px;">{data["practice_name"]}</h1>'
            
        about_text = data['about_text']
        bg_image_url = data['bg_image_url']
        
        mid = (len(doctors) + 1) // 2
        col1_drs = doctors[:mid]
        col2_drs = doctors[mid:]
        
        services = data['services']
        mid_s = (len(services) + 1) // 2
        
        # VARIANT 1 (Without Doctor Photos)
        col1_v1 = "".join([render_v1_row(d['name'], idx % 2 == 0) for idx, d in enumerate(col1_drs)])
        col2_v1 = "".join([render_v1_row(d['name'], idx % 2 != 0) for idx, d in enumerate(col2_drs)])
        col1_serv_v1 = "".join([render_v1_row(s, idx % 2 == 0) for idx, s in enumerate(services[:mid_s])])
        col2_serv_v1 = "".join([render_v1_row(s, idx % 2 != 0) for idx, s in enumerate(services[mid_s:])])

        html_v1 = TEMPLATE_V1.format(
            practice_name=data['practice_name'], logo_html=logo_html,
            col1_doctors_html=col1_v1, col2_doctors_html=col2_v1,
            col1_services_html=col1_serv_v1, col2_services_html=col2_serv_v1,
            about_text=about_text, bg_image_url=bg_image_url
        )
        html_path_v1 = os.path.join(args.output_dir, "display_v1_no_photos.html")
        png_path_v1 = os.path.join(args.output_dir, "display_v1_no_photos.png")
        with open(html_path_v1, "w", encoding="utf-8") as f: f.write(html_v1)
        print("Rendering Variant 1 (Without Doctor Photos)...")
        render_screenshot(p, html_path_v1, png_path_v1)

        # VARIANT 2 (Strict Doctor Profile Photos & Allied Health Icons)
        col1_v2 = "".join([render_v2_row(d, idx % 2 == 0) for idx, d in enumerate(col1_drs)])
        col2_v2 = "".join([render_v2_row(d, idx % 2 != 0) for idx, d in enumerate(col2_drs)])
        col1_serv_v2 = "".join([render_v2_service_row(s, idx % 2 == 0) for idx, s in enumerate(services[:mid_s])])
        col2_serv_v2 = "".join([render_v2_service_row(s, idx % 2 != 0) for idx, s in enumerate(services[mid_s:])])

        html_v2 = TEMPLATE_V2.format(
            practice_name=data['practice_name'], logo_html=logo_html,
            col1_doctors_html=col1_v2, col2_doctors_html=col2_v2,
            col1_services_html=col1_serv_v2, col2_services_html=col2_serv_v2,
            about_text=about_text, bg_image_url=bg_image_url
        )
        html_path_v2 = os.path.join(args.output_dir, "display_v2_with_photos.html")
        png_path_v2 = os.path.join(args.output_dir, "display_v2_with_photos.png")
        with open(html_path_v2, "w", encoding="utf-8") as f: f.write(html_v2)
        print("Rendering Variant 2 (Strict Doctor Profile Photos & Allied Health Icons)...")
        render_screenshot(p, html_path_v2, png_path_v2)

        # VARIANT 3 (White Theme With Strict Doctor Profile Photos & Top-Aligned About Us)
        # Always show exactly 3 rows: compute column count from number of doctors
        import math
        v3_cols = max(1, math.ceil(len(doctors) / 3))  # e.g. 6 docs -> 2 cols x 3 rows; 9 docs -> 3 cols x 3 rows
        v3_docs = doctors[:v3_cols * 3]                 # take exactly enough doctors for 3 full rows
        cards_v3 = "".join([render_v3_card(d, idx % 2 == 0) for idx, d in enumerate(v3_docs)])

        html_v3 = TEMPLATE_V3.format(
            practice_name=data['practice_name'], logo_html=logo_html,
            modern_cards_html=cards_v3, about_text=about_text, bg_image_url=bg_image_url,
            ad_image_url=ad_image_url, v3_grid_cols=v3_cols
        )
        html_path_v3 = os.path.join(args.output_dir, "display_v3_modern.html")
        png_path_v3 = os.path.join(args.output_dir, "display_v3_modern.png")
        with open(html_path_v3, "w", encoding="utf-8") as f: f.write(html_v3)
        print("Rendering Variant 3 (Modern White Theme With Top-Aligned About Us)...")
        render_screenshot(p, html_path_v3, png_path_v3)

        # VARIANT 4 (Dark Mode Glassmorphism)
        dark_cards_v4 = "".join([render_v3_card(d, idx % 2 == 0) for idx, d in enumerate(doctors[:9])])
        html_v4 = TEMPLATE_V4.format(
            practice_name=data['practice_name'], logo_html=logo_html,
            dark_cards_html=dark_cards_v4, about_text=about_text, bg_image_url=bg_image_url
        )
        html_path_v4 = os.path.join(args.output_dir, "display_v4_dark_glass.html")
        png_path_v4 = os.path.join(args.output_dir, "display_v4_dark_glass.png")
        with open(html_path_v4, "w", encoding="utf-8") as f: f.write(html_v4)
        print("Rendering Variant 4 (Dark Mode Glassmorphism Cyber-Medical)...")
        render_screenshot(p, html_path_v4, png_path_v4)

        # VARIANT 5 (Minimalist Executive Healthcare Board)
        exec_cards_v5 = "".join([render_v5_card(d, idx % 2 == 0) for idx, d in enumerate(doctors[:10])])
        html_v5 = TEMPLATE_V5.format(
            practice_name=data['practice_name'], logo_html=logo_html,
            exec_cards_html=exec_cards_v5, about_text=about_text
        )
        html_path_v5 = os.path.join(args.output_dir, "display_v5_minimalist.html")
        png_path_v5 = os.path.join(args.output_dir, "display_v5_minimalist.png")
        with open(html_path_v5, "w", encoding="utf-8") as f: f.write(html_v5)
        print("Rendering Variant 5 (Minimalist Executive Healthcare Board)...")
        render_screenshot(p, html_path_v5, png_path_v5)

        # VARIANT 6 (Emerald Botanical Wellness Sanctuary)
        botanical_cards_v6 = "".join([render_v6_card(d, idx % 2 == 0) for idx, d in enumerate(doctors[:9])])
        html_v6 = TEMPLATE_V6.format(
            practice_name=data['practice_name'], logo_html=logo_html,
            botanical_cards_html=botanical_cards_v6, about_text=about_text
        )
        html_path_v6 = os.path.join(args.output_dir, "display_v6_botanical.html")
        png_path_v6 = os.path.join(args.output_dir, "display_v6_botanical.png")
        with open(html_path_v6, "w", encoding="utf-8") as f: f.write(html_v6)
        print("Rendering Variant 6 (Emerald Botanical Wellness Sanctuary)...")
        render_screenshot(p, html_path_v6, png_path_v6)

        # VARIANT 7 (Nordic Swiss High-Contrast Slate)
        swiss_cards_v7 = "".join([render_v7_card(d, idx % 2 == 0) for idx, d in enumerate(doctors[:10])])
        html_v7 = TEMPLATE_V7.format(
            practice_name=data['practice_name'], logo_html=logo_html,
            swiss_cards_html=swiss_cards_v7, about_text=about_text
        )
        html_path_v7 = os.path.join(args.output_dir, "display_v7_nordic_swiss.html")
        png_path_v7 = os.path.join(args.output_dir, "display_v7_nordic_swiss.png")
        with open(html_path_v7, "w", encoding="utf-8") as f: f.write(html_v7)
        print("Rendering Variant 7 (Nordic Swiss High-Contrast Slate)...")
        render_screenshot(p, html_path_v7, png_path_v7)

        # VARIANT 8 (Appointment Status Board)
        import math, random
        from datetime import datetime as _dt
        _now = _dt.now()
        current_time = _now.strftime("%I:%M %p").lstrip('0')
        try:
            current_date = _now.strftime("%A, %-d %B %Y")   # Linux/macOS
        except ValueError:
            current_date = _now.strftime("%A, %#d %B %Y")   # Windows fallback
        appt_number = random.randint(30, 85)
        appt_room   = random.randint(1, 5)
        statuses  = ['seeing', 'seeing', 'seeing', 'late', 'unavail']
        wait_opts = [10, 15, 20, 25, 30, 35, 40]
        v8_docs   = doctors[:8]   # show up to 8 doctors in status table
        room_nums = random.sample(range(1, 12), min(len(v8_docs), 10)) + list(range(12, 20))
        status_rows_html = "".join([
            render_v8_status_row(
                d,
                random.choice(statuses),
                random.choice(wait_opts),
                room_nums[i]
            ) for i, d in enumerate(v8_docs)
        ])
        ticker_msgs = [
            ("Flu Vaccinations Now Available", "Ask Reception to Book Your Appointment Today"),
            ("New Patients Welcome", "Call Us or Book Online Today"),
            ("Health Assessments Available", "Speak to Your Doctor for More Information"),
        ]
        ticker_msg_1, ticker_msg_2 = random.choice(ticker_msgs)
        html_v8 = TEMPLATE_V8.format(
            practice_name=data['practice_name'], logo_html=logo_html,
            current_time=current_time, current_date=current_date,
            appt_number=appt_number, appt_room=appt_room,
            status_rows_html=status_rows_html,
            ticker_msg_1=ticker_msg_1, ticker_msg_2=ticker_msg_2
        )
        html_path_v8 = os.path.join(args.output_dir, "display_v8_appt_status.html")
        png_path_v8  = os.path.join(args.output_dir, "display_v8_appt_status.png")
        with open(html_path_v8, "w", encoding="utf-8") as f: f.write(html_v8)
        print("Rendering Variant 8 (Appointment Status Board)...")
        render_screenshot(p, html_path_v8, png_path_v8)

    print("\nSUCCESS! Produced ALL 8 Display Board Image Variants (1920x1080):")
    print(f"  1. {png_path_v1}")
    print(f"  2. {png_path_v2} (Classic List With Photos & Allied Health Icons)")
    print(f"  3. {png_path_v3} (Modern White Theme Cards & Top-Aligned About Us)")
    print(f"  4. {png_path_v4} (Dark Mode Glassmorphism)")
    print(f"  5. {png_path_v5} (Minimalist Executive Split Layout)")
    print(f"  6. {png_path_v6} (Emerald Botanical Wellness Sanctuary)")
    print(f"  7. {png_path_v7} (Nordic Swiss High-Contrast Slate)")
    print(f"  8. {png_path_v8} (Appointment Status Board)")

if __name__ == "__main__":
    main()
