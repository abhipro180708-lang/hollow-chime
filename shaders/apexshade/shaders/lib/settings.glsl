// ==============================================================================
// ApexShade v1.0.0 — User-Configurable Options (Iris & OptiFine GUI)
// ==============================================================================

#define SHADOW_QUALITY 1        // [0 1 2]
const int shadowMapResolution = 1024; // [512 1024 2048]
const float shadowDistance = 76.0;
const float shadowDistanceRenderMul = 1.0;
const float sunPathRotation = -32.0;
const float ambientOcclusionLevel = 0.85;

#define COLORED_TORCHLIGHT 1    // [0 1]
#define TORCH_WARMTH 1.00       // [0.50 0.75 1.00 1.25 1.50]
#define EMISSIVE_BOOST 1.25     // [0.80 1.00 1.25 1.50 1.80]

#define WAVING_FLORA 1          // [0 1]
#define WAVING_WATER 1          // [0 1]
#define WATER_REFLECTIONS 1     // [0 1]
#define WATER_CLARITY 0.62      // [0.35 0.50 0.62 0.75 0.90]

#define GOD_RAYS 1              // [0 1]
#define GOD_RAY_STRENGTH 0.55   // [0.20 0.35 0.55 0.75 1.00]
#define FOG_ENABLED 1           // [0 1]
#define FOG_DENSITY 0.75        // [0.25 0.50 0.75 1.00 1.35]
#define GOLDEN_HOUR_STRENGTH 1.00 // [0.40 0.70 1.00 1.30 1.60]

#define BLOOM_ENABLED 1         // [0 1]
#define BLOOM_STRENGTH 0.38     // [0.15 0.25 0.38 0.55 0.75]
#define TONEMAP_MODE 0          // [0 1]
#define EXPOSURE 1.08           // [0.85 0.95 1.08 1.20 1.35]
#define VIBRANCE 1.18           // [0.95 1.05 1.18 1.30 1.45]
#define VIGNETTE_ENABLED 1      // [0 1]
#define SHARPEN_STRENGTH 0.28   // [0.00 0.15 0.28 0.45 0.65]
