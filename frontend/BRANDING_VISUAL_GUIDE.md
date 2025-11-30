# FeedAdmin Branding - Quick Visual Guide

## 🎨 Color Palette Reference

```
Primary (Deep Blue):    #223E97  ███████████
Secondary (Teal):       #18C3A8  ███████████
Accent (Green):         #3EB489  ███████████
Dark Navy:              #1A1F36  ███████████
Light Background:       #F5F7FA  ███████████
```

---

## 📍 Logo Placement Map

### 1. **Landing Page** (`/`)
```
┌─────────────────────────────────────┐
│                                     │
│        [FeedAdmin Logo]             │
│                                     │
│   Multi-School Management System    │
│   Smart admin to school fees        │
│                                     │
│   [Feature Cards with Brand Colors] │
│                                     │
│   [Register]  [Sign In]             │
│                                     │
└─────────────────────────────────────┘
```

### 2. **Login Page** (`/login`)
```
┌─────────────────────────────────────┐
│                                     │
│        [FeedAdmin Logo]             │
│        Welcome Back                 │
│                                     │
│   [Username Input]                  │
│   [Password Input]                  │
│                                     │
│   [Sign In Button - Blue Gradient]  │
│                                     │
└─────────────────────────────────────┘
```

### 3. **Register Page** (`/register`)
```
┌─────────────────────────────────────┐
│                                     │
│        [FeedAdmin Logo]             │
│     Register Your School            │
│                                     │
│   [School Name]                     │
│   [Mobile Number]                   │
│   [Email]                           │
│   [Username]                        │
│   [Password]                        │
│                                     │
│   [Info Box - Teal/Green Gradient]  │
│   [Register Button - Blue Gradient] │
│                                     │
└─────────────────────────────────────┘
```

### 4. **Sidebar - Desktop** (All Dashboard Pages)
```
┌────────────────────────┐
│ ┌────────────────────┐ │
│ │  FeedAdmin Logo    │ │ ← Blue/Teal gradient background
│ └────────────────────┘ │
│                        │
│  ┌──────────────────┐  │
│  │ [User Avatar]    │  │
│  │ Username         │  │
│  │ Role             │  │
│  │                  │  │
│  │ School Name      │  │
│  │ [School Logo]    │  │ ← Placeholder for school logo
│  └──────────────────┘  │
│                        │
│  → Dashboard           │ ← Active state: Blue gradient
│    ClassRooms          │
│    Students            │
│    Staff               │
│    Fee Records         │
│    Salary Records      │
│    Attendance          │
│                        │
│  [Logout Button]       │
│                        │
└────────────────────────┘
```

### 5. **Sidebar - Mobile** (Collapsible)
```
Top Bar:
┌────────────────────────────────────┐
│ [FeedAdmin Logo]        [☰ Menu]  │
└────────────────────────────────────┘

When Menu Open:
┌────────────────────────┐
│ [FeedAdmin Logo]  [✕]  │
├────────────────────────┤
│  [User Info Section]   │
│  [School Logo Space]   │
├────────────────────────┤
│  Navigation Items...   │
│                        │
│  [Logout]              │
└────────────────────────┘
```

---

## 🎯 School Logo Implementation Areas

### Current State: **Placeholder Ready**

**Location in Sidebar:**
```tsx
{user.school_name && (
  <div className="school-info-card">
    <p>School: {user.school_name}</p>
    
    {/* 👇 School Logo Space */}
    <div className="school-logo-placeholder">
      <span>School Logo</span>
    </div>
  </div>
)}
```

**Styling Applied:**
- Dashed border with teal accent
- White background
- 32px height (h-8)
- Centered content
- Rounded corners
- Gradient card background

**Ready for Implementation:**
When you add school logo upload feature, simply replace the placeholder:
```tsx
{schoolLogoUrl ? (
  <Image src={schoolLogoUrl} alt="School Logo" width={80} height={32} />
) : (
  <span className="text-xs text-muted-foreground">School Logo</span>
)}
```

---

## 🎨 Component Color Usage

### Buttons
```tsx
// Primary CTA
bg-gradient-to-r from-[#223E97] to-[#223E97]/90

// Secondary/Outlined
border-[#223E97] text-[#223E97] hover:bg-[#223E97] hover:text-white
```

### Navigation
```tsx
// Active state
bg-gradient-to-r from-primary to-primary/90 text-primary-foreground

// Hover state
hover:bg-accent/10 hover:text-accent-foreground
```

### Cards & Borders
```tsx
// Accent borders
border-[#18C3A8]/20

// Success/Info boxes
bg-gradient-to-r from-[#18C3A8]/10 to-[#3EB489]/10
```

### Text
```tsx
// Headings with gradient
bg-gradient-to-r from-[#223E97] to-[#18C3A8] bg-clip-text text-transparent

// Links
text-[#223E97] hover:text-[#18C3A8]

// Muted text
text-[#1A1F36]/60
```

---

## 📐 Logo Sizes

| Location          | Width | Height | Class        |
|-------------------|-------|--------|--------------|
| Landing Hero      | 300px | Auto   | `h-20`       |
| Login/Register    | 200px | Auto   | `h-12-14`    |
| Sidebar Desktop   | 160px | Auto   | `h-9`        |
| Sidebar Mobile    | 140px | Auto   | `h-7-8`      |
| School Logo Space | 80px  | 32px   | `h-8`        |

---

## ✅ Pages Updated

- ✅ `/` - Landing page
- ✅ `/login` - Login page
- ✅ `/register` - Registration page
- ✅ All dashboard pages (via Sidebar component)
- ✅ School Admin dashboards
- ✅ Staff dashboards
- ✅ Student dashboards

---

## 🚀 Testing Checklist

- [ ] Visit landing page - Logo appears in hero
- [ ] Navigate to login - Logo in header
- [ ] Go to register - Logo in card
- [ ] Login as school admin - Logo in sidebar
- [ ] Check mobile view - Logo scales properly
- [ ] Verify all buttons use brand colors
- [ ] Check active navigation states
- [ ] Confirm school logo placeholder shows
- [ ] Test dark mode (colors adjusted)

---

**Everything is ready! Your FeedAdmin branding is now live across the entire application! 🎉**
