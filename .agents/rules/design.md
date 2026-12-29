# Design Standards

- Use shared tokens. No one-off colours, sizes or timings.
- Every component has default, hover, focus, pressed, disabled, loading, empty, error and success states where relevant.
- Navigation: users always know where they are, what they can do next and how to go back.
- Motion gives feedback, shows change or guides attention: 150-300ms for small interactions, up to 500ms for screen transitions. Animate transform and opacity where possible. Respect reduced motion.
- Be eye-catching through one memorable idea, strong type and colour, not effects on everything. Avoid generic AI looks.
- WCAG 2.2 AA, full keyboard support, touch targets at least 44px.
- Fast on a mid-range phone. For web: LCP under 2.5s, INP under 200ms, CLS under 0.1.
- Ask before adding any large library.
