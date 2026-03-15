# LinkedIn Generator - Frontend Architecture Plan

## Executive Summary

Frontend modern untuk LinkedIn Generator dengan tech stack **Next.js 14+ (App Router)**, **TypeScript**, **Tailwind CSS**, dan **shadcn/ui**. Desain mengutamakan UX yang intuitif dengan real-time preview dan copy-paste experience yang seamless.

---

## 1. Tech Stack

### Core Framework
| Tech | Version | Purpose |
|------|---------|---------|
| Next.js | 14+ | React Framework dengan App Router |
| TypeScript | 5+ | Type Safety |
| React | 18+ | UI Library |

### Styling & UI
| Tech | Purpose |
|------|---------|
| Tailwind CSS | Utility-first CSS |
| shadcn/ui | Component library (Radix-based) |
| Framer Motion | Animations & transitions |
| Lucide React | Icon library |

### State Management
| Tech | Purpose |
|------|---------|
| Zustand | Global state management |
| TanStack Query (React Query) | Server state & caching |
| React Hook Form | Form handling |
| Zod | Schema validation |

### Development Tools
| Tech | Purpose |
|------|---------|
| ESLint | Linting |
| Prettier | Code formatting |
| Husky | Git hooks |

---

## 2. Project Structure

```
frontend/
├── app/                          # Next.js App Router
│   ├── layout.tsx               # Root layout
│   ├── page.tsx                 # Home page
│   ├── globals.css              # Global styles
│   ├── (routes)/
│   │   ├── generate/            # Generate page
│   │   ├── history/             # History page (v2)
│   │   └── settings/            # Settings page
│   ├── api/                     # API routes (if needed)
│   └── layout/
│       ├── providers.tsx        # Context providers
│       └── metadata.ts          # Site metadata
├── components/
│   ├── ui/                      # shadcn/ui components
│   ├── features/                # Feature components
│   │   ├── generator/
│   │   │   ├── input-form.tsx   # Input form section
│   │   │   ├── tone-selector.tsx
│   │   │   ├── preview-card.tsx
│   │   │   └── action-buttons.tsx
│   │   └── shared/
│   │       ├── header.tsx
│   │       ├── footer.tsx
│   │       └── sidebar.tsx
│   └── hooks/                   # Custom hooks
├── lib/
│   ├── api/                     # API client
│   │   ├── client.ts            # Axios/fetch setup
│   │   ├── types.ts             # API types
│   │   └── endpoints.ts         # API endpoints
│   ├── store/                   # Zustand stores
│   ├── utils/                   # Utility functions
│   └── constants.ts             # App constants
├── types/                       # Global TypeScript types
├── public/                      # Static assets
└── tests/                       # Test files
```

---

## 3. Feature Breakdown

### MVP Features (Phase 1)

#### 3.1 Content Generator
- **Input Form**: Activity & Achievement text areas
- **Tone Selector**: Visual cards untuk 4 tones (Professional, Casual, Storytelling, Inspirational)
- **Language Toggle**: Indonesia / English
- **Options**: Toggle hashtags & hook
- **Generate Button**: dengan loading state

#### 3.2 Live Preview
- **LinkedIn Card Preview**: Simulasi tampilan di LinkedIn
- **Character Counter**: dengan warning jika > 3000
- **Engagement Badge**: High/Medium/Low indicator
- **Copy to Clipboard**: One-click copy

#### 3.3 Result Display
- **Tab View**: Full Content | Hook | Body | Hashtags
- **Edit Mode**: Inline editing untuk fine-tuning
- **Regenerate**: Quick regenerate dengan options yang sama

### Phase 2 Features
- **History**: Save generated content ke local storage
- **Templates**: Pre-defined templates
- **Export**: Markdown, PDF
- **Analytics**: Track engagement estimates

---

## 4. API Integration

### Endpoints Mapping

```typescript
// lib/api/endpoints.ts
export const API_ENDPOINTS = {
  GENERATE: '/api/v1/generate',
  HEALTH: '/api/v1/health',
  TONES: '/api/v1/tones',
  TEMPLATES: '/api/v1/templates',
} as const;
```

### Types (Auto-generated dari OpenAPI)

```typescript
// types/api.ts
export interface ContentRequest {
  activity: string;
  achievement?: string;
  tone: 'professional' | 'casual' | 'storytelling' | 'inspirational';
  language: 'id' | 'en';
  content_type?: 'achievement' | 'announcement' | 'insight' | 'story';
  include_hashtags: boolean;
  include_hook: boolean;
  max_length: number;
}

export interface GeneratedContent {
  content: string;
  hook?: string;
  body: string;
  hashtags: string[];
  estimated_engagement: 'high' | 'medium' | 'low';
  character_count: number;
  metadata: {
    model: string;
    provider: string;
    processing_time_ms: number;
    request_id: string;
  };
}
```

---

## 5. UI/UX Design

### 5.1 Layout Structure

```
┌─────────────────────────────────────────────────────────┐
│  Header (Logo + Navigation)                             │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌─────────────────────┐  ┌─────────────────────────┐  │
│  │                     │  │                         │  │
│  │   INPUT FORM        │  │   PREVIEW CARD          │  │
│  │                     │  │   (LinkedIn-style)      │  │
│  │   • Activity        │  │                         │  │
│  │   • Achievement     │  │   ┌─────────────────┐   │  │
│  │   • Tone Cards      │  │   │ Profile Header  │   │  │
│  │   • Language        │  │   │ Content Text    │   │  │
│  │   • Options         │  │   │ #hashtags       │   │  │
│  │                     │  │   └─────────────────┘   │  │
│  │   [Generate]        │  │                         │  │
│  │                     │  │   [Copy] [Regenerate]   │  │
│  └─────────────────────┘  └─────────────────────────┘  │
│                                                         │
├─────────────────────────────────────────────────────────┤
│  Footer                                                 │
└─────────────────────────────────────────────────────────┘
```

### 5.2 Design System

#### Colors (Dark Mode First)
```css
/* Primary */
--primary: #0A66C2;        /* LinkedIn Blue */
--primary-hover: #004182;

/* Background */
--bg-primary: #0F0F0F;     /* Main bg */
--bg-secondary: #1A1A1A;   /* Cards */
--bg-tertiary: #262626;    /* Inputs */

/* Text */
--text-primary: #FFFFFF;
--text-secondary: #B0B0B0;
--text-muted: #666666;

/* Accents */
--success: #00C853;
--warning: #FFB300;
--error: #FF1744;
```

#### Typography
- **Font**: Inter (Google Fonts)
- **Headings**: 600-700 weight
- **Body**: 400 weight

### 5.3 Key Interactions

1. **Tone Selection**: Card dengan hover effect, selected state dengan border primary
2. **Generate**: Button dengan loading spinner, disabled state saat generating
3. **Copy**: Toast notification "Copied to clipboard!"
4. **Character Count**: Progress bar yang berubah warna (green → yellow → red)

---

## 6. State Management

### Zustand Stores

```typescript
// store/generator-store.ts
interface GeneratorState {
  // Form state
  formData: ContentRequest;
  setFormData: (data: Partial<ContentRequest>) => void;
  resetForm: () => void;
  
  // Result state
  result: GeneratedContent | null;
  setResult: (result: GeneratedContent) => void;
  clearResult: () => void;
  
  // UI state
  isGenerating: boolean;
  setIsGenerating: (value: boolean) => void;
  activeTab: 'full' | 'hook' | 'body' | 'hashtags';
  setActiveTab: (tab: string) => void;
}
```

### TanStack Query

```typescript
// hooks/use-generate.ts
export function useGenerate() {
  return useMutation({
    mutationFn: async (data: ContentRequest) => {
      const response = await apiClient.post<GeneratedContent>(
        API_ENDPOINTS.GENERATE, 
        data
      );
      return response.data;
    },
  });
}
```

---

## 7. Component Architecture

### 7.1 Smart Components (Containers)
- `GeneratorPage`: Orchestrates the entire flow
- `InputForm`: Handles form state & validation
- `PreviewCard`: Displays generated content

### 7.2 Presentational Components
- `ToneCard`: Individual tone option
- `LinkedInPreview`: Mock LinkedIn post view
- `CharacterCounter`: Visual counter with progress
- `CopyButton`: Clipboard functionality

### 7.3 Shared Components
- `Header`: Navigation & branding
- `Footer`: Links & info
- `Toast`: Notifications
- `Skeleton`: Loading states

---

## 8. Implementation Roadmap

### Week 1: Setup & Foundation
- [ ] Initialize Next.js project dengan shadcn/ui
- [ ] Setup folder structure & configs
- [ ] Install dependencies
- [ ] Setup API client & types
- [ ] Create base layout & navigation

### Week 2: Core Features
- [ ] Build Input Form component
- [ ] Build Tone Selector component
- [ ] Build Preview Card component
- [ ] Integrate dengan API
- [ ] Add loading & error states

### Week 3: Polish & UX
- [ ] Add animations (Framer Motion)
- [ ] Implement copy-to-clipboard
- [ ] Add toast notifications
- [ ] Responsive design
- [ ] Dark mode refinement

### Week 4: Testing & Deploy
- [ ] Unit tests (Vitest)
- [ ] E2E tests (Playwright)
- [ ] Performance optimization
- [ ] Deploy to Vercel

---

## 9. API Mocking (Development)

```typescript
// lib/mocks/handlers.ts
export const handlers = [
  http.post('/api/v1/generate', async ({ request }) => {
    await delay(1500); // Simulate network delay
    return HttpResponse.json({
      content: "🚀 Just completed my AWS certification!\\n\\nAfter 2 months of preparation...",
      hook: "🚀 Just completed my AWS certification!",
      body: "After 2 months of preparation...",
      hashtags: ["#AWS", "#Certification", "#Cloud"],
      estimated_engagement: "high",
      character_count: 245,
    });
  }),
];
```

---

## 10. Performance Considerations

- **React Server Components**: Gunakan untuk static content
- **Streaming**: Untuk progressive loading
- **Image Optimization**: Next.js Image component
- **Code Splitting**: Automatic dengan Next.js
- **Debouncing**: Input fields (500ms)

---

## Next Steps

1. **Review & Approve**: Diskusikan plan ini
2. **Design Mockups**: Buat Figma designs (opsional)
3. **Start Implementation**: Week 1 tasks

Apakah ada yang mau didiskusikan atau dimodifikasi dari plan ini? 🚀
