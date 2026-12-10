---
name: Meghana IAS Academy
description: State-exam preparation and academy enquiry site
colors:
  charcoal: "#171412"
  academy-red: "#c40d16"
  academy-red-deep: "#a20c14"
  ink: "#211917"
  muted: "#675751"
  line: "#e4d7cd"
  warm-surface: "#f8efe5"
  white: "#fff"
typography:
  display:
    fontFamily: "Georgia, Times New Roman, serif"
    fontWeight: 700
  body:
    fontFamily: "DM Sans, Arial, sans-serif"
    fontWeight: 400
rounded:
  sm: "5px"
  md: "8px"
  lg: "11px"
  xl: "14px"
spacing:
  xs: "8px"
  sm: "12px"
  md: "20px"
  lg: "34px"
components:
  button-primary:
    backgroundColor: "{colors.academy-red}"
    textColor: "{colors.white}"
    rounded: "{rounded.md}"
    padding: "0 17px"
  card:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.lg}"
---

# Design System: Meghana IAS Academy

## Overview

**Creative North Star: "The Public-Exam Briefing Desk"**

A warm, focused education interface that combines the authority of an academy with the clarity of a daily preparation board. Dark charcoal establishes the header and hero, while academy red marks actions and commission-specific emphasis. The visual language stays structured and readable rather than celebratory.

**Key Characteristics:**
- Charcoal and red establish a strong institutional identity.
- Warm cream surfaces separate sections without heavy decoration.
- Serif display headings provide authority; DM Sans keeps operational text direct.

## Colors

### Primary
- **Academy Red** (`#c40d16`): Main actions and brand emphasis.
- **Academy Red Deep** (`#a20c14`): Hover states, focused links and footer contrast.

### Neutral
- **Charcoal** (`#171412`): Header, hero and high-contrast text fields.
- **Ink** (`#211917`): Main body and heading text.
- **Muted Brown** (`#675751`): Supporting copy.
- **Warm Line** (`#e4d7cd`): Borders and separators.
- **Cream Surface** (`#f8efe5`): Section background.
- **White** (`#fff`): Cards and form surfaces.

## Typography

**Display Font:** Georgia, Times New Roman, serif
**Body Font:** DM Sans, Arial, sans-serif

**Character:** Editorial confidence for headings and clean, compact utility for instructions and links.

### Hierarchy
- **Display** (700, 36-56px, 1.08): Hero and major section headings.
- **Headline** (700, 24-38px, 1.15): Section and enquiry headings.
- **Title** (700, 16-17px, 1.25): Cards and resource labels.
- **Body** (400-500, 11-15px, 1.55): Form content, descriptions and links.

## Layout

The page uses a centered 1120px container with 20px side gutters, collapsing responsively at 800px and 600px. Exam cards use four columns, resource cards use three, and both become single-column layouts on small screens. The hero pairs copy with an exam-update board, then becomes a single-column editorial stack on mobile.

## Elevation & Depth

Depth comes primarily from low-contrast borders and restrained shadows around cards and the update board. The system is flat for routine surfaces and elevates only interactive or elevated containers.

## Shapes

Corners are compact and practical: 5-8px for controls, 11-14px for cards and panels. Silhouettes stay rectangular with occasional circular icon medallions and soft section cards.

## Components

### Buttons
- **Shape:** 8px radius.
- **Primary:** Academy red background, white text and 44px height.
- **Hover:** Deep red background and a small upward shift.
- **Outline:** Charcoal fill with a warm line border.

### Cards
- **Style:** White or warm-surface background, warm neutral border and restrained shadow.
- **Behavior:** Exam cards lift slightly on hover.

### Inputs
- **Style:** White background, warm neutral 1px border and 7px radius.
- **Height:** 43px for text, select and phone inputs.

### Navigation
- **Style:** Dark charcoal, white-to-warm text, red 3px bottom rule.
- **Mobile:** Collapsible list with dropdown details rendered inline.

## Do's and Don'ts

- **Do** keep current-notification details subordinate to actionable study resources.
- **Do** preserve clear commission and exam-group labels.
- **Do** maintain the academy red as a purposeful action color.
- **Don't** present unofficial or unsourced exam dates as confirmed.
- **Don't** add visual clutter that competes with the preparation resources.
