# Medical Centre Waiting Room Display Board Generator

An automated Python script powered by Playwright to scrape medical centre websites (doctors, photos, logos, about info) and generate 8 distinct 1920x1080 digital display board image variants for clinic waiting rooms.

## Features

- **Automated Web Scraping**: Extracts doctor profiles, names, titles, and photos from Wix, WordPress, and standard websites.
- **8 Visual Variants**:
  1. Classic Display (List layout, no photos)
  2. Classic Display with Doctor Profile Photos & Allied Health Icons
  3. Modern Clean White Theme Cards with Top-Aligned About Us Card
  4. Dark Mode Glassmorphism Cyber-Medical Display
  5. Minimalist Executive Healthcare Split Layout Board
  6. Emerald Botanical Wellness Sanctuary Theme
  7. Nordic Swiss High-Contrast Slate
  8. Appointment Status & Wait Time Board (Live clock, wait times, room numbers)
- **High Resolution Output**: Renders pixel-perfect 1920x1080 PNG images ready for TV display screens.

## Requirements

- Python 3.8+
- Playwright (`pip install playwright`)

## Usage

```bash
python scripts/generate_display.py --url "https://example-medical-centre.com.au/our-team/" --output-dir "./output"
```
