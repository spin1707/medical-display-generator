---
name: medical-display-generator
description: >-
  Generates 7 distinct 1920x1080 waiting room digital display board image variants for any medical centre website URL: 1) classic without doctor photos, 2) classic list with doctor profile photos, 3) modern white theme card grid, 4) dark mode glassmorphism cyber-medical display, 5) minimalist executive split layout, 6) emerald botanical wellness sanctuary, and 7) nordic swiss high-contrast slate. Scrapes doctor photos, practice logo, About Us text directly from website, and clinic background details.
---

# Medical Display Board Generator

## Overview
This skill takes any medical centre website URL (e.g. `inter-health.com.au` or any General Practice website), scrapes doctor profile photos (via Wix media components, HotDoc/HealthEngine profile links, or DOM parsing), practice logo, **About Us overview text directly from the target website**, and clinic background images, and produces **7 distinct 1920x1080 digital waiting room display board variants**:

1. **Variant 1 (`display_v1_no_photos.png`)**: Classic table layout displaying doctor availability status without profile photos, featuring the practice's official logo, scraped About Us text, and background image backdrop.
2. **Variant 2 (`display_v2_with_photos.png`)**: Enhanced classic list layout featuring scraped doctor profile photos/avatars, qualifications, practice logo, scraped About Us section, and IN/OUT status badges.
3. **Variant 3 (`display_v3_modern.png`)**: Modern white theme grid card design featuring doctor headshots, clean status pills, official logo, and scraped About Us card.
4. **Variant 4 (`display_v4_dark_glass.png`)**: Dark Mode Glassmorphism Cyber-Medical design with glowing neon status indicators (`#06d6a0` / `#ef4444`), semi-transparent backdrop blur cards, official logo, and scraped About Us text.
5. **Variant 5 (`display_v5_minimalist.png`)**: Minimalist Executive Healthcare split layout with high-res circular doctor headshots, royal navy accents, scraped About Us section, and reception assistance guide.
6. **Variant 6 (`display_v6_botanical.png`)**: Emerald Botanical Wellness Sanctuary design with warm sage/forest emerald tones, organic rounded cards, golden accents, and warm clinic backdrop.
7. **Variant 7 (`display_v7_nordic_swiss.png`)**: Nordic Swiss High-Contrast Slate layout with bold grid typography, electric cyan & emerald status accents, live practitioner counters, and sleek executive overview.

## Key Features
- **Scraped About Us Text Integration:** Automatically extracts the practice's actual overview statement directly from the target website `<p>` paragraphs and integrates it into the About Us panel across all variants.
- **Multi-Strategy Logo Extraction:** Automatically parses `<header>`, `<img id="logo">`, `srcSet`, `og:image`, and SVG logos from the clinic website to display the official logo on top-left.
- **Strict Doctor Photo Scraping:** Scrapes doctor profile images from website URLs and Wix media components (`static.wixstatic.com/media`), falling back to a clean initials avatar if a photo is missing.

## Quick Start

Execute the generator script with any medical centre URL to automatically produce all 7 display variants:

```bash
python C:\Users\Marco\.gemini\config\skills\medical-display-generator\scripts\generate_display.py --url "https://www.inter-health.com.au/" --output-dir "C:\Users\Marco\.gemini\antigravity\brain\<conversation-id>"
```

## Generated Outputs
- **Variant 1 (Classic Table - No Photos):** `display_v1_no_photos.png` & `display_v1_no_photos.html`
- **Variant 2 (Classic List - With Photos):** `display_v2_with_photos.png` & `display_v2_with_photos.html`
- **Variant 3 (Modern White Theme):** `display_v3_modern.png` & `display_v3_modern.html`
- **Variant 4 (Dark Glassmorphism):** `display_v4_dark_glass.png` & `display_v4_dark_glass.html`
- **Variant 5 (Minimalist Executive):** `display_v5_minimalist.png` & `display_v5_minimalist.html`
- **Variant 6 (Botanical Wellness Sanctuary):** `display_v6_botanical.png` & `display_v6_botanical.html`
- **Variant 7 (Nordic Swiss High-Contrast Slate):** `display_v7_nordic_swiss.png` & `display_v7_nordic_swiss.html`
