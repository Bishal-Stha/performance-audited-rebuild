// Deliberately bloated legacy helper module simulating unused/unpruned bundle weight.
// Includes a large static region/browser formatting lookup table retained at runtime.

const LEGACY_DEVICE_MATRIX = Array.from({ length: 420 }, (_, i) => ({
  id: `legacy-device-profile-${String(i).padStart(4, '0')}`,
  family: ['desktop-chrome', 'mobile-safari', 'tablet-webkit', 'legacy-ie', 'tv-browser'][i % 5],
  viewport: `${320 + (i % 12) * 120}x${568 + (i % 9) * 100}`,
  locale: ['en-US', 'en-GB', 'fr-FR', 'de-DE', 'es-ES', 'ja-JP', 'pt-BR'][i % 7],
  timezone: ['America/Los_Angeles', 'America/New_York', 'Europe/London', 'Europe/Berlin', 'Asia/Tokyo'][i % 5],
  density: [1, 1.5, 2, 2.5, 3][i % 5],
  capabilities: {
    webp: i % 3 !== 0,
    avif: i % 5 === 0,
    touch: i % 2 === 0,
    reducedMotion: i % 7 === 0,
    legacyGridFallback: i % 4 === 0,
  },
}));

const LEGACY_EVENT_SCHEMA = Array.from({ length: 180 }, (_, idx) => ({
  event: `roastery_legacy_metric_event_${idx}`,
  version: '1.0.0-deprecated',
  channel: ['web', 'kiosk', 'email', 'qr'][idx % 4],
  description: `Deprecated tracking definition retained from the previous site build for slot ${idx}.`,
  fields: ['session_id', 'referrer_campaign', 'device_bucket', 'scroll_quartile', 'variant_token'],
}));

export function initLegacyAnalytics(pageName) {
  // Retains both static tables in the main bundle even though only a tiny count is returned.
  const digest = {
    pageName,
    profilesLoaded: LEGACY_DEVICE_MATRIX.length,
    schemasLoaded: LEGACY_EVENT_SCHEMA.length,
    sampleProfile: LEGACY_DEVICE_MATRIX[0].id,
    sampleSchema: LEGACY_EVENT_SCHEMA[0].event,
  };
  if (typeof window !== 'undefined') {
    window.__LEGACY_ANALYTICS_DEBUG__ = digest;
  }
  return digest;
}
